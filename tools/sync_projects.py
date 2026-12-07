"""Pull jobs marked 'Show on website' from the Bassett portal (SharePoint list 'Jobs')
and write projects.json + project photos for the public site. Standard library only."""
import json, os, re, urllib.parse, urllib.request

T, C, SITE = (os.environ[k] for k in ("TENANT_ID", "CLIENT_ID", "SITE_ID"))
G = "https://graph.microsoft.com/v1.0/"

def req(url, data=None, raw=False, tok=None):
    r = urllib.request.Request(url, data=data, headers={"Authorization": "Bearer " + tok} if tok else {})
    with urllib.request.urlopen(r, timeout=60) as f:
        b = f.read()
    return b if raw else json.loads(b)

# No stored secret: GitHub vouches for this workflow (OIDC) and Entra trusts that via a federated credential.
gh = urllib.request.Request(os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"] + "&audience=api://AzureADTokenExchange",
                            headers={"Authorization": "Bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})
with urllib.request.urlopen(gh, timeout=30) as f:
    assertion = json.loads(f.read())["value"]
tok = req(f"https://login.microsoftonline.com/{T}/oauth2/v2.0/token", urllib.parse.urlencode({
    "client_id": C, "grant_type": "client_credentials", "scope": "https://graph.microsoft.com/.default",
    "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer", "client_assertion": assertion}).encode())["access_token"]

items, url = [], G + f"sites/{SITE}/lists/Jobs/items?expand=fields&$top=500"
while url:
    j = req(url, tok=tok); items += [i["fields"] for i in j["value"]]; url = j.get("@odata.nextLink")

os.makedirs("img/projects", exist_ok=True)
out = []
for f in items:
    if f.get("WebPublish") != "Yes":
        continue
    title = f.get("WebTitle") or f.get("JobName") or ""
    photo = ""
    try:
        ph = (json.loads(f.get("WebPhoto") or "[]") or [{}])[0]
        if ph.get("path"):
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") + os.path.splitext(ph["path"])[1].lower()
            data = req(G + f"sites/{SITE}/drive/root:/{urllib.parse.quote(ph['path'])}:/content", raw=True, tok=tok)
            open("img/projects/" + slug, "wb").write(data); photo = "img/projects/" + slug
    except Exception as e:
        print("photo skipped for", title, e)
    out.append({"title": title, "client": f.get("OwnerClient", ""), "location": f.get("Address", ""),
                "market": f.get("WebSector", ""), "status": f.get("WebStatus") or ("Completed" if f.get("Active") == "No" else "In progress"),
                "description": f.get("WebBlurb", ""), "photo": photo})
json.dump(out, open("projects.json", "w"), indent=1)
print(len(out), "projects written")
