'use strict';
for(const row of ledger){
 for(const leg of row.legs){
   leg.tx ??= row.tx;
   leg.utc ??= row.utc;
 }
}
const el = id => document.getElementById(id);
const money = n => Number(n).toLocaleString('en-US',{style:'currency',currency:'USD'});
const later = ledger.filter(x=>x.period!=='Original' && x.state==='Inferred');
const sum = rows=>rows.reduce((n,r)=>n+Number(r.usd),0);
const pct = (a,b)=>(100*a/b).toFixed(2)+'%';
const controls=['query','fund','period','state'];
let page=0, lateOnly=false, selected;
const size=6;
for(const name of [...new Set(ledger.map(x=>x.state))].sort())el('state').add(new Option(name,name));
function update(){
 const t=Number(el('cut').value), rows=later.filter(x=>x.seconds>60*t);
 el('minutes').textContent=t;
 el('cut').setAttribute('aria-valuetext',t+' minutes');
 el('count').textContent=el('cbar').style.width=pct(rows.length,later.length);
 el('weight').textContent=el('vbar').style.width=pct(sum(rows),sum(later));
 for(const cell of document.querySelectorAll('[data-segment]')){
  const cohort=later.filter(x=>cell.dataset.segment==='small'?Number(x.usd)<100000:Number(x.usd)>=100000);
  cell.textContent=pct(sum(cohort.filter(x=>x.seconds>60*t)),sum(cohort));
 }
 el('remaining').textContent=rows.length+' cases · '+money(sum(rows))+' estimated gross';
 el('late').textContent='Later matches past '+t+' min';
 if(lateOnly){page=0;render()}
}
const reasons={
 'Manager':'The manager event and ordered token legs agree. The recipient may be an intermediary.',
 'Additional candidate':'Additional ordered legs passed the expanded rule. Review the transaction before accepting it.',
 'Inferred':'The amount and route fit. Payment instructions and ownership are unknown.',
 'Unresolved':'No transfer on the fixed route qualified. The original tolerance is unchanged.',
 'Ambiguous event':'The event alone cannot distinguish a redemption from a book entry.',
 'Book entry':'The marker and call indicate a book entry. No payment is assumed.',
 'Unclassified':'The evidence is insufficient for an accepted route.'
};
function node(tag,text,parent){
 const n=document.createElement(tag);n.textContent=text;parent.append(n);return n;
}
function detail(r){
 const root=el('detail');root.replaceChildren();if(!r)return;root.scrollTop=0;
 node('p',r.fund+' · '+r.period+' · block '+r.block,root).className='label';
 node('h3',r.state,root);
 node('p',reasons[r.state],root);
 node('p',r.shares+' shares'+(r.usd?' · '+money(r.usd)+' estimated gross':'')+(r.usdc?' · '+r.usdc+' USDC':'')+(r.seconds?' · '+(r.seconds/60).toFixed(1)+' min':''),root);
 if(r.manager_balance)node('p','Separate instant manager balance at block end · '+Number(r.manager_balance).toLocaleString('en-US',{maximumFractionDigits:6})+' USDC',root);
 node('p','Request time unknown',root).className='note';
 const list=node('ol','',root);
 for(const z of [{...r,role:'Share burn'},...r.legs].sort((a,b)=>a.utc.localeCompare(b.utc)||a.index-b.index)){
  const item=node('li','',list);
  node('strong',z.role,item);
  node('div',z.utc+' UTC · log '+z.index,item);
  if(z.delta!==undefined)node('div','Transfer minus burn estimate '+Number(z.delta).toFixed(6)+' USDC',item);
  if(z.alt!==undefined)node('div','At transfer-block price '+Number(z.alt).toFixed(6)+' USDC',item);
  if(z.tx!==r.tx || z.role==='Share burn')node('code',z.tx,item);
 }
 node('p','Investor receipt and final settlement unknown.',root).className='note';
 const link=node('a','Link to this burn',root);link.href='#case-'+r.block+'-'+r.index;
}
function render(){
 const q=el('query').value.trim().toLowerCase();
 const rows=ledger.filter(r=>(!lateOnly||later.includes(r)&&r.seconds>60*el('cut').value)
 &&controls.slice(1).every(k=>!el(k).value||r[k]===el(k).value)
 &&(!q||[r.block,r.tx,r.utc,...r.legs.map(z=>z.tx)].some(x=>String(x).includes(q))));
 const group=rows.slice(page*size,(page+1)*size);
 if(!group.includes(selected))selected=group[0];
 el('result').textContent=rows.length? (page*size+1)+'–'+(page*size+group.length)+' of '+rows.length+' burns':'No matching burns. Try clearing filters.';
 el('list').replaceChildren();
 for(const r of group){
  const b=node('button','',el('list'));
  node('strong',r.fund+' · '+r.block+' / '+r.index,b);
  node('span',r.state,b);
  b.setAttribute('aria-pressed',String(selected===r));b.onclick=()=>{selected=r;render();el('detail').focus()};
 }
 el('prev').disabled=!page;el('next').disabled=page*size+size>=rows.length;
 el('late').setAttribute('aria-pressed',String(lateOnly));detail(selected);
}
function reset(){controls.forEach(k=>el(k).value='');lateOnly=false;page=0;selected=null}
function openCase(block,index){
 reset();el('query').value=block;selected=ledger.find(r=>r.block==block&&(index===undefined||r.index==index));render();el('detail').focus();
}
function follow(){const m=location.hash.match(/^#case-(\d+)(?:-(\d+))?$/);if(m)openCase(m[1],m[2])}
window.addEventListener('hashchange',follow);
document.addEventListener('click',event=>{
 const link=event.target.closest('a[href^="#case-"]');
 if(link && location.hash===link.hash)follow();
});
el('cut').oninput=update;el('reset').onclick=()=>{el('cut').value=5;update()};
el('clear').onclick=()=>{reset();render()};
el('late').onclick=()=>{const on=!lateOnly;reset();lateOnly=on;render()};
el('miss').onclick=()=>{reset();el('state').value='Unresolved';render()};
el('example').onclick=()=>openCase(26456883);
el('prev').onclick=()=>{page--;render()};el('next').onclick=()=>{page++;render()};
controls.forEach(k=>el(k).oninput=()=>{page=0;render()});
update();render();follow();
