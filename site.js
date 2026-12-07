/* Bassett public site. SITE_EMAIL: the inbox the site shows for contact & job inquiries.
   Leave it blank and the email lines stay hidden; fill it in and they appear on every page. */
var SITE_EMAIL = "";
(function(){
  var m=document.getElementById("menu"), n=document.getElementById("nav");
  if(m&&n) m.onclick=function(){ var o=n.classList.toggle("open"); m.setAttribute("aria-expanded",o?"true":"false"); };
  var y=document.getElementById("yr"); if(y) y.textContent=new Date().getFullYear();
  if(SITE_EMAIL){
    document.querySelectorAll(".email-link").forEach(function(a){ a.href="mailto:"+SITE_EMAIL; a.textContent=SITE_EMAIL; });
    document.querySelectorAll(".email-only").forEach(function(e){ e.classList.remove("hide"); });
    document.querySelectorAll(".email-line").forEach(function(e){ e.innerHTML=' &middot; <a href="mailto:'+SITE_EMAIL+'">'+SITE_EMAIL+'</a>'; });
  }
})();
/* Projects page: projects.json is rewritten automatically from the portal's Jobs list
   (jobs with "Show on website" = Yes). The cards already on the page are the fallback. */
(function(){
  var box=document.getElementById("proj-list"); if(!box||!window.fetch) return;
  function e(s){ return String(s==null?"":s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];}); }
  fetch("projects.json",{cache:"no-cache"}).then(function(r){ return r.ok?r.json():null; }).then(function(list){
    if(!list||!list.length) return;
    list.sort(function(a,b){ return (a.status==="In progress"?0:1)-(b.status==="In progress"?0:1); });
    box.innerHTML=list.map(function(p){
      var ph=p.photo?'<div class="ph" style="background:url(\''+e(p.photo)+'\') center/cover"></div>':'<div class="ph">'+e(p.title)+'</div>';
      return '<div class="card">'+ph+'<div><h3>'+e(p.title)+'</h3><div class="meta">'+(p.client?'<span class="tag">'+e(p.client)+'</span>':'')+(p.location?'<span class="tag">'+e(p.location)+'</span>':'')+(p.market?'<span class="tag">'+e(p.market)+'</span>':'')+(p.status==="In progress"?'<span class="tag live">In progress</span>':'')+'</div><p>'+e(p.description)+'</p></div></div>';
    }).join("");
  }).catch(function(){});
})();
