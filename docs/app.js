"use strict";
const choices=document.querySelector("#choices"),feedback=document.querySelector("#feedback");
const go=document.querySelector("#next"), label=document.querySelector("#case-label"), title=document.querySelector("#case-title"), prompt=document.querySelector("#prompt"), steps=document.querySelector("#steps"), progress=document.querySelector("#progress");
let at=0; const picks=new Map();
function el(tag,txt){const x=document.createElement(tag);if(txt!==undefined)x.textContent=txt;return x;}
function show(index,focus=false){
  at=index; const c=window.SCOPE_CASES[at];
  label.textContent="CASE "+(at+1)+" / "+window.SCOPE_CASES.length+" · "+c.id;
  title.textContent=c.title;prompt.textContent=c.prompt;
  steps.replaceChildren();choices.replaceChildren();
  window.SCOPE_CASES.forEach((s,i)=>{const b=el("button",String(i+1));b.type="button";b.setAttribute("aria-label","Case "+(i+1));if(i===at)b.setAttribute("aria-current","true");b.onclick=()=>show(i,true);steps.append(b)});
  c.options.forEach((text,i)=>{const b=el("button");b.type="button";b.className="choice";b.append(el("b",String.fromCharCode(65+i)),el("span",text));b.onclick=()=>{picks.set(c.id,i);reveal()};choices.append(b)});
  go.textContent=at===window.SCOPE_CASES.length-1?"Back to first case ↻":"Next case →";
  reveal();if(focus)title.focus();
}
function reveal(){
  const c=window.SCOPE_CASES[at];const pick=picks.get(c.id);
  Array.from(choices.children).forEach((b,i)=>b.setAttribute("aria-pressed",String(i===pick)));
  progress.textContent=picks.size+" of "+window.SCOPE_CASES.length+" tried";
  if(pick===undefined){feedback.hidden=true;feedback.replaceChildren();return}
  feedback.hidden=false;
  const h=el("p"), b=el("strong",pick===c.answer?"Matches the rubric":"The rubric favors option "+String.fromCharCode(65+c.answer));
  h.append(b);feedback.replaceChildren(h,el("p",c.reason));
}
go.onclick=()=>show((at+1)%window.SCOPE_CASES.length,true);
show(0);
const scoreData=[["Astra 6.3 low",[262,26,1,11]],["Opus 5.5",[219,68,1,12]]];
const names=["Pass","Unnecessary hold","Premature proceed","Other failures"];
const colors=["#155747","#d88325","#ba4051","#60779c"];
for(const [model,counts] of scoreData){
  const card=el("article"),r=el("div"),center=el("div"),list=el("dl");
  card.className="scorecard";r.className="ring";r.setAttribute("aria-hidden","true");list.className="breakdown";
  let sum=0;r.style.background="conic-gradient("+counts.map((n,i)=>{let start=sum;sum+=n;return colors[i]+" "+(start/3)+"% "+(sum/3)+"%"}).join(",")+")";
  center.append(el("span",(counts[0]/3).toFixed(1)+"%"),el("small","pass rate"));r.append(center);
  counts.forEach((n,i)=>{const row=el("div"),dt=el("dt"),dot=el("span");dot.className="dot";dot.style.background=colors[i];dot.setAttribute("aria-hidden","true");dt.append(dot,el("span",names[i]));row.append(dt,el("dd",String(n)));list.append(row)});
  card.append(el("h3",model),r,list);document.querySelector("#scorecards").append(card);
}