/* Presentation behavior; no external service, solver or LLM is called. */
const demos=new Map();
for(const element of document.querySelectorAll('[data-demo]')){
  const kind=element.dataset.demo;
  let day=2;
  function render(){
    const states=DemoState.partition(kind,day);
    element.querySelector('[data-status]').textContent=`Exemplo: ${kind==='rf'?'decidir':'reconsiderar'} as ativações do dia ${day}.`;
    for(const cell of element.querySelectorAll('[data-state-cell]')){
      const state=states[Number(cell.dataset.day)-1];
      cell.className=state;
      cell.innerHTML=state==='active'?`${kind==='rf'?'Decidir':'Rever'}<br>0 ou 1`:state==='fixed'?'Fixo':'Relaxado';
    }
    for(const button of element.querySelectorAll('[data-select-day]'))button.setAttribute('aria-pressed',String(Number(button.dataset.selectDay)===day));
    element.querySelector('[data-action=prev]').disabled=day===1;
    element.querySelector('[data-action=next]').disabled=day===4;
    if(kind==='rf'){
      const text=document.querySelector('[data-rf-explanation]');
      text.textContent=day===2?'Ao avançar para o dia 3: dias 1–2 fixos; dia 3: decidir 0 ou 1; dia 4 relaxado.':day===4?'Último bloco: dias 1–3 fixos; dia 4 inteiro. A viabilidade ainda precisa ser verificada.':`Depois de resolver o dia ${day}, fixar esse bloco e avançar para o dia ${day+1}.`;
    }
  }
  const move=delta=>{day=DemoState.step(day,delta);render();};
  element.addEventListener('click',event=>{
    const b=event.target.closest('button');if(!b)return;
    if(b.dataset.selectDay)day=Number(b.dataset.selectDay);
    else if(b.dataset.action==='reset')day=2;
    else day=DemoState.step(day,b.dataset.action==='next'?1:-1);
    render();
  });
  demos.set(kind,{move,reset:()=>{day=2;render();}});render();
}
const flow=document.querySelector('.interactive-flow');
const stages=['Problema dos cartões','RF: construção inicial','FO: busca de melhorias','Estagnação e checkpoint','Cópias do mesmo checkpoint','Seis condições de recuperação','Continuação independente de FO','Avaliação de qualidade e custos'];
let stage=-1;
function renderFlow(){
  flow.classList.toggle('focused',stage>=0);
  for(const node of flow.querySelectorAll('[data-stage]'))node.classList.toggle('focus',Number(node.dataset.stage)===stage);
  document.querySelector('[data-flow-status]').textContent=stage<0?'Visão completa':stages[stage];
  document.querySelector('[data-flow-prev]').disabled=stage<0;
  document.querySelector('[data-flow-next]').disabled=stage===7;
}
function moveFlow(delta){stage=Math.max(-1,Math.min(7,stage+delta));renderFlow();}
document.querySelector('[data-flow-prev]').addEventListener('click',()=>moveFlow(-1));
document.querySelector('[data-flow-next]').addEventListener('click',()=>moveFlow(1));
document.querySelector('[data-flow-all]').addEventListener('click',()=>{stage=-1;renderFlow();});renderFlow();
let returnFocus;
function openDialog(id){returnFocus=document.activeElement;const dialog=document.getElementById(id);dialog.showModal();Reveal.configure({keyboard:false});dialog.querySelector('.dialog-close').focus();}
for(const dialog of document.querySelectorAll('dialog')){
  dialog.querySelector('.dialog-close').addEventListener('click',()=>dialog.close());
  dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();}});
  dialog.addEventListener('close',()=>{Reveal.configure({keyboard:true});returnFocus?.focus();});
}
document.querySelector('.flow-open').addEventListener('click',()=>openDialog('conditions-dialog'));
document.getElementById('help-open').addEventListener('click',()=>openDialog('help-dialog'));
function stepCurrent(delta){
  const current=Reveal.getCurrentSlide();const demo=current.querySelector('[data-demo]');
  if(demo)demos.get(demo.dataset.demo).move(delta);
  else if(current.querySelector('.interactive-flow'))moveFlow(delta);
}
Reveal.initialize({width:1280,height:720,scrollActivationWidth:0,margin:.025,center:false,hash:true,slideNumber:'c',showSlideNumber:'all',progress:true,controls:true,controlsTutorial:false,transition:matchMedia('(prefers-reduced-motion: reduce)').matches?'none':'fade',transitionSpeed:'fast',autoAnimate:false,plugins:[RevealNotes],pdfSeparateFragments:false,keyboardCondition:event=>!document.querySelector('dialog[open]')&&!/INPUT|TEXTAREA|SELECT/.test(event.target.tagName)}).then(()=>{
  Reveal.addKeyBinding({keyCode:219,key:'[',description:'Recuar demonstração'},()=>stepCurrent(-1));
  Reveal.addKeyBinding({keyCode:221,key:']',description:'Avançar demonstração'},()=>stepCurrent(1));
});
