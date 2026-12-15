const assert=require('node:assert/strict');const vm=require('node:vm');const fs=require('node:fs');const path=require('node:path');
const ctx=vm.createContext({arr:v=>Array.isArray(v)?v:[]});vm.runInContext(fs.readFileSync(path.join(__dirname,'../web/assets/trace.js'),'utf8'),ctx);
const model={anexo_8_revision:1,submissions:[{anexo_numero:8,revision:1,es_actual:1,estado:'observado',fecha_presentacion:'2026-12-15'}],evaluaciones:[{anexo_numero:9,revision:1,resultado:'observado',fecha_evaluacion:'2026-12-16'}],asignaciones:[]};
assert.equal(ctx.activityAuditRow(8,model,true).state,'Observado');
model.anexo_8_revision=2;model.submissions=[{anexo_numero:8,revision:2,es_actual:1,estado:'presentado',fecha_presentacion:'2026-12-17'}];model.asignaciones=[{anexo_numero:9,revision:2,activo:1,estado:'pendiente'}];
assert.equal(ctx.activityAuditRow(8,model,true).state,'Registrado · subsanado');assert.equal(ctx.activityAuditRow(8,model,true).when,'2026-12-17');assert.match(ctx.activityAuditRow(9,model,true).state,/reevaluación pendiente/);assert.match(ctx.activityAuditRow(9,model,true).sub,/revisión 1/);
model.evaluaciones.push({anexo_numero:9,revision:2,resultado:'aprobado',fecha_evaluacion:'2026-12-18'});assert.match(ctx.activityAuditRow(9,model,true).state,/evaluación parcial/);
model.asignaciones[0].estado='aprobado';model.fecha_aprobacion_inicial='2026-12-18';assert.equal(ctx.activityAuditRow(8,model,true).state,'Aprobado');assert.equal(ctx.activityAuditRow(9,model,true).state,'Aprobado');
assert.equal(vm.runInContext('Object.values(tracePhaseDescriptions).every(x=>x.length===6)',ctx),true);console.log('9 comprobaciones de auditoría y fases correctas');
