const $ = id => document.getElementById(id);
const pageNames = {overview:"Command Center",scanner:"Smart Scam Scanner",dna:"Scam DNA Explorer",payment:"Payment Trust Firewall",counterfactual:"Counterfactual Lab",evidence:"Evidence Vault",research:"Research Lab",identity:"Identity Review",journey:"Scam Journey Guide",rescue:"Victim Rescue",sources:"Official Help & Sources"};
function showPage(name){
  document.querySelectorAll(".page").forEach(p=>p.classList.toggle("show",p.id===name));
  document.querySelectorAll(".nav").forEach(n=>n.classList.toggle("active",n.dataset.page===name));
  $("pageTitle").textContent=pageNames[name]||"FINSHIELD AI";
  if(name==="dna") loadGraph(); if(name==="evidence") loadEvidence(); if(name==="research") loadCases(); if(name==="rescue") loadRescue(); if(name==="sources") loadSources();
}
document.querySelectorAll(".nav").forEach(n=>n.addEventListener("click",()=>showPage(n.dataset.page)));
async function getJSON(url,opts){const r=await fetch(url,opts);const d=await r.json();if(!r.ok)throw new Error(d.error||"Request failed");return d}
function chip(score){return score>=65?"risk-high":score>=30?"risk-medium":"risk-low"}
function riskLabel(score){return score>=65?"High":score>=30?"Medium":"Low"}
async function loadDashboard(){
 const d=await getJSON("/api/dashboard");$("totalCases").textContent=d.total_cases;$("highRisk").textContent=d.high_risk;$("mediumRisk").textContent=d.medium_risk;$("evidenceCount").textContent=d.evidence_items;
 $("recentCases").innerHTML=d.recent.map(c=>`<div class="case-item"><div><b>${esc(c.title)}</b><small>${esc(c.category)} · ${esc(c.label)}</small></div><span class="risk-chip ${chip(c.risk)}">${c.risk} · ${riskLabel(c.risk)}</span></div>`).join("");
}
function esc(s){return String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function loadSample(){$("scanText").value="Guaranteed 30% monthly returns. Act now, limited time. Contact our advisor on Telegram and send the investment amount to a personal account to activate your risk-free profit."}
async function runScan(){
 const box=$("scanResult");box.innerHTML="<p>Analysing entered content…</p>";
 try{const d=await getJSON("/api/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({content:$("scanText").value,kind:$("scanKind").value})});
 box.innerHTML=`<div class="eyebrow">TRANSPARENT RULE-BASED RESULT</div><div class="score-wrap"><div class="score ${d.risk_level.toLowerCase()}">${d.risk_score}</div><div class="score-label"><b>${d.risk_level} risk indicators</b><small>${esc(d.analysis_type)}</small></div></div><p>${esc(d.disclaimer)}</p><h3 class="mt">Matched warning signs</h3>${d.findings.map(f=>`<div class="finding"><b>${esc(f.title)} <span style="color:#8a94a7">+${f.points}</span></b><p>${esc(f.explanation)}</p></div>`).join("")}<div class="recommend"><b>Suggested next steps</b><ul>${d.recommendations.map(x=>`<li>${esc(x)}</li>`).join("")}</ul></div>`;
 }catch(e){box.innerHTML=`<p>${esc(e.message)}</p>`}
}
function paymentReview(){
 let risk=12, reasons=[];const recipient=$("recipient").value,channel=$("requestChannel").value,pressure=$("pressure").value;
 if(recipient==="unknown"){risk+=28;reasons.push("Recipient has not been independently verified.")}if(recipient==="mismatch"){risk+=42;reasons.push("Recipient does not match the claimed organisation.")}if(channel!=="Official app or known channel"){risk+=15;reasons.push("Payment request arrived through a less verifiable channel.")}if(pressure==="yes"){risk+=18;reasons.push("Urgency or pressure is present.")}risk=Math.min(risk,97);
 $("paymentResult").innerHTML=`<div class="eyebrow">ADVISORY REVIEW · NOT A TRANSACTION BLOCK</div><div class="score-wrap"><div class="score ${riskLabel(risk).toLowerCase()}">${risk}</div><div class="score-label"><b>${riskLabel(risk)} caution level</b><small>Illustrative checklist score</small></div></div><h3>Why this needs attention</h3>${reasons.length?reasons.map(x=>`<div class="finding"><p>${esc(x)}</p></div>`).join(""):"<p>No warning selected in this checklist. Still verify independently."}<div class="recommend"><b>Before paying</b><ul><li>Verify recipient details using an independently obtained official contact.</li><li>Never share OTP, UPI PIN, password or remote access.</li><li>Pause if the request is unexpected or urgent.</li></ul></div>`;
}
async function simulateRisk(){
 const changes=[...document.querySelectorAll('#counterfactual input[type=checkbox]:checked')].map(x=>x.value);
 const d=await getJSON("/api/simulate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({base:Number($("baseScore").value),changes})});
 $("simResult").innerHTML=`<div class="eyebrow">SCENARIO COMPARISON</div><div class="score-wrap"><div class="score ${d.level.toLowerCase()}">${d.score}</div><div class="score-label"><b>${d.level} illustrative score</b><small>Starting score: ${$("baseScore").value}</small></div></div><h3>Evidence changes applied</h3>${d.changes.length?d.changes.map(c=>`<div class="finding"><b>${esc(c.factor)}</b><p>Score adjustment: ${c.change>0?"+":""}${c.change}</p></div>`).join(""):"<p>No changes selected.</p>"}<div class="recommend">${esc(d.note)}</div>`;
}
async function loadCases(){
 const rows=await getJSON("/api/cases");$("allCases").innerHTML=`<table><thead><tr><th>Case</th><th>Category</th><th>Risk</th><th>Label</th><th>Indicators</th></tr></thead><tbody>${rows.map(c=>`<tr><td><b>${esc(c.title)}</b><br><small>${esc(c.summary)}</small></td><td>${esc(c.category)}</td><td><span class="risk-chip ${chip(c.risk)}">${c.risk} · ${riskLabel(c.risk)}</span></td><td>${esc(c.label)}</td><td>${c.indicators.map(esc).join(", ")}</td></tr>`).join("")}</tbody></table>`;
}
async function loadGraph(){
 const d=await getJSON("/api/graph"),el=$("graphCanvas"),w=el.clientWidth||800,h=440;
 const cases=d.nodes.filter(n=>n.type==="case"),inds=d.nodes.filter(n=>n.type==="indicator");
 const pos={};cases.forEach((n,i)=>pos[n.id]={x:w*.23,y:(i+1)*h/(cases.length+1)});inds.forEach((n,i)=>pos[n.id]={x:w*.72,y:(i+1)*h/(inds.length+1)});
 let lines=d.edges.map(e=>`<line class="graph-line" x1="${pos[e.from].x}" y1="${pos[e.from].y}" x2="${pos[e.to].x}" y2="${pos[e.to].y}"/>`).join("");
 let nodes=d.nodes.map(n=>{let p=pos[n.id],fill=n.type==="case"?"node-case":"node-indicator",label=n.label.length>26?n.label.slice(0,24)+"…":n.label;return `<circle class="${fill}" cx="${p.x}" cy="${p.y}" r="${n.type==="case"?8:6}"/><text class="node-text" x="${p.x+12}" y="${p.y+4}">${esc(label)}</text>`}).join("");
 el.innerHTML=`<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="xMidYMid meet">${lines}${nodes}</svg>`;
}
async function saveEvidence(){
 const desc=$("evidenceDesc").value.trim();if(!desc){$("evidenceFeedback").textContent="Enter a short description first.";return}
 try{const d=await getJSON("/api/evidence",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({evidence_type:$("evidenceType").value,description:desc})});$("evidenceFeedback").innerHTML=`<div class="feedback">Saved locally. SHA-256: ${esc(d.sha256)}</div>`;$("evidenceDesc").value="";loadEvidence();loadDashboard()}catch(e){$("evidenceFeedback").textContent=e.message}
}
async function loadEvidence(){
 const d=await getJSON("/api/evidence");$("evidenceList").innerHTML=d.length?d.map(x=>`<div class="case-item"><div><b>${esc(x.evidence_type)}</b><small>${esc(x.description)}</small><br><small>SHA-256: ${esc(x.sha256.slice(0,22))}…</small></div><span class="tag">LOCAL</span></div>`).join(""):"<p>No evidence records saved yet.</p>";
}
loadDashboard().catch(()=>{}); 

async function identityReview(){
 const payload={registration:$("idRegistration").checked,official_domain:$("idDomain").checked,contact_match:$("idContact").checked,payment_match:$("idPayment").checked,independent_source:$("idIndependent").checked};
 try{const d=await getJSON("/api/identity-review",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
 $("identityResult").innerHTML=`<h3>${esc(d.status)}</h3><p>${esc(d.note)}</p><h4>Checks marked complete</h4>${d.checked.length?d.checked.map(x=>`<div class="finding">${esc(x)}</div>`).join(""):"<p>None marked complete.</p>"}<h4>Still to check</h4>${d.not_checked.length?d.not_checked.map(x=>`<div class="finding">${esc(x)}</div>`).join(""):"<p>All checklist items marked. Independent review is still necessary.</p>"}`;
 }catch(e){$("identityResult").textContent=e.message}
}
async function saveRescue(){
 const payload={name:$("rescueName").value,contact:$("rescueContact").value,incident_date:$("rescueDate").value,amount:$("rescueAmount").value,description:$("rescueDesc").value};
 try{const d=await getJSON("/api/rescue",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
 $("rescueFeedback").innerHTML=`<div class="feedback">Incident record saved locally. Record ID: ${d.id}<br>SHA-256: ${esc(d.sha256)}</div>`;$("rescueDesc").value="";loadRescue();
 }catch(e){$("rescueFeedback").textContent=e.message}
}
async function loadRescue(){
 try{const d=await getJSON("/api/rescue");$("rescueList").innerHTML=d.length?d.map(x=>`<div class="case-item"><div><b>Incident #${x.id} · ${esc(x.incident_date)}</b><small>${esc(x.description)}</small><small>Hash: ${esc(x.sha256.slice(0,24))}…</small></div><span class="tag">LOCAL</span></div>`).join(""):"<p>No incident records saved.</p>"}catch(e){$("rescueList").textContent=e.message}
}
async function loadSources(){
 try{const d=await getJSON("/api/threat-sources");$("sourceList").innerHTML=d.map(x=>`<div class="source-card"><b>${esc(x.name)}</b><small>${esc(x.purpose)}</small><small>${esc(x.mode)} · No live connection</small><a href="${esc(x.url)}" target="_blank" rel="noopener noreferrer">Open official resource ↗</a></div>`).join("")}catch(e){$("sourceList").textContent=e.message}
}
