const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const path=require('node:path');
const ctx=vm.createContext({demo:false});
vm.runInContext(fs.readFileSync(path.join(__dirname,'../web/assets/trace.js'),'utf8'),ctx);
const checks=[['proyectos','finalizado'],['actividades','actividad_certificada'],['voluntariado','voluntariado_certificado']];
for(const [kind,state] of checks){
 for(const act of [false,true]){
  const result=ctx.traceProgress(kind,state,5,act);
  assert.equal(result.pct,100);assert.equal(result.final,true);assert.equal(result.status.join(','),'done,done,done,done,done,done');
 }
}
for(const [kind,state] of [['proyectos','cierre'],['actividades','actividad_certificacion'],['voluntariado','voluntariado_en_certificacion'],['voluntariado','voluntariado_en_convalidacion']]){
 const result=ctx.traceProgress(kind,state,5,true);assert.equal(result.pct,83);assert.equal(result.final,false);assert.equal(result.status[5],'active');
}
const incomplete=ctx.traceProgress('proyectos','en_ejecucion',3,false);assert.equal(incomplete.status[2],'missing');assert.equal(incomplete.pct,33);
for(const [kind,state] of [['proyectos','no_presentado'],['proyectos','desaprobado'],['actividades','actividad_no_presentada']]){
 const result=ctx.traceProgress(kind,state,2,true);assert.equal(result.status[2],'stopped');assert.ok(result.pct<100);
}
console.log('14 escenarios de avance verificados.');
