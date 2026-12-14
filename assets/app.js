const fmt=(n,d=0)=>n==null?"—":Number(n).toLocaleString("en-US",{maximumFractionDigits:d});
fetch("data/summary.json").then(r=>{if(!r.ok)throw new Error("Summary unavailable");return r.json()}).then(data=>{
 const m=data.metrics||{};
 const metrics=[
  ["ON-TIME DELIVERY",m.on_time_delivery_rate==null?"—":(m.on_time_delivery_rate*100).toFixed(1)+"%",`${fmt(m.eligible_delivered_orders)} eligible delivered orders`],
  ["LATE DELIVERY RATE",m.late_delivery_rate==null?"—":(m.late_delivery_rate*100).toFixed(1)+"%",`${fmt(m.late_orders)} late orders`],
  ["REVIEW SCORE GAP",m.review_score_gap==null?"—":fmt(m.review_score_gap,2)+" pts",`${fmt(m.review_mean_on_time,2)} on-time vs ${fmt(m.review_mean_late,2)} late`],
  ["FREIGHT / ITEM VALUE",m.freight_to_item_value_ratio==null?"—":(m.freight_to_item_value_ratio*100).toFixed(1)+"%","Customer-facing freight charges"]
 ];
 document.getElementById("metrics").innerHTML=metrics.map(([k,v,n])=>`<div class="metric"><span>${k}</span><strong>${v}</strong><small>${n}</small></div>`).join("");
 const findings=data.findings||[];
 document.getElementById("findings").innerHTML=findings.map(f=>`<article class="finding"><div class="tag">${f.id} / DATA FINDING</div><h3>${f.title}</h3><p><b>Evidence:</b> ${f.evidence}</p><p><b>Interpretation:</b> ${f.interpretation}</p>${f.test?`<p><b>Test:</b> ${f.test}</p>`:""}</article>`).join("");
}).catch(()=>{document.getElementById("metrics").innerHTML="<p>Analysis summary unavailable. Run the Python pipeline and publish the generated site/data/summary.json file.</p>"});


// Small, purposeful interactions that preserve the editorial feel.
const menuButton=document.querySelector(".menu-toggle");
const mainNav=document.querySelector(".nav nav");
if(menuButton&&mainNav){
 menuButton.addEventListener("click",()=>{
  const open=mainNav.classList.toggle("is-open");
  menuButton.setAttribute("aria-expanded",String(open));
  menuButton.setAttribute("aria-label",open?"Close navigation":"Open navigation");
  menuButton.querySelector("span").textContent=open?"−":"＋";
 });
 mainNav.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>{
  mainNav.classList.remove("is-open");menuButton.setAttribute("aria-expanded","false");
  menuButton.querySelector("span").textContent="＋";
 }));
}
const progress=document.getElementById("readingProgress");
const updateProgress=()=>{
 if(!progress)return;
 const max=document.documentElement.scrollHeight-innerHeight;
 progress.style.width=(max>0?Math.min(100,scrollY/max*100):0)+"%";
};
addEventListener("scroll",updateProgress,{passive:true});updateProgress();
const revealTargets=document.querySelectorAll("main>section, .exhibits figure, .workstreams article, .priority-list article, .method article");
revealTargets.forEach(el=>el.classList.add("reveal"));
if("IntersectionObserver" in window){
 const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{
  if(entry.isIntersecting){entry.target.classList.add("is-visible");observer.unobserve(entry.target)}
 }),{threshold:.08,rootMargin:"0px 0px -35px 0px"});
 revealTargets.forEach(el=>observer.observe(el));
}else revealTargets.forEach(el=>el.classList.add("is-visible"));
const navLinks=[...document.querySelectorAll('.nav nav a[href^="#"]')];
const sections=navLinks.map(a=>document.querySelector(a.getAttribute("href"))).filter(Boolean);
if("IntersectionObserver" in window&&sections.length){
 const sectionObserver=new IntersectionObserver(entries=>entries.forEach(entry=>{
  if(entry.isIntersecting){navLinks.forEach(a=>a.removeAttribute("aria-current"));const active=navLinks.find(a=>a.getAttribute("href")==="#"+entry.target.id);if(active)active.setAttribute("aria-current","location")}
 }),{rootMargin:"-25% 0px -65% 0px"});
 sections.forEach(section=>sectionObserver.observe(section));
}
