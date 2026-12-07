/* Pure, testable state model. These states illustrate partitions, not solver results. */
(function(root){
  const checkedDay=day=>{if(!Number.isInteger(day)||day<1||day>4)throw new RangeError('Dia deve estar entre 1 e 4.');return day;};
  const partition=(kind,day)=>{checkedDay(day);if(!['rf','fo'].includes(kind))throw new TypeError('Método desconhecido.');return [1,2,3,4].map(d=>d===day?'active':kind==='rf'&&d>day?'relaxed':'fixed');};
  const step=(day,delta)=>Math.max(1,Math.min(4,checkedDay(day)+delta));
  const api={partition,step};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  else root.DemoState=api;
})(typeof globalThis!=='undefined'?globalThis:this);
