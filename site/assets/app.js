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
