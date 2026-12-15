const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const dialog={open:false,innerHTML:'',setAttribute(){},addEventListener(){},showModal(){this.open=true},close(){this.open=false}};
const messages=[];
const ctx=vm.createContext({document:{addEventListener(){},createElement(){return dialog},body:{append(){}}},E:v=>String(v),flash:v=>messages.push(v),errorText:e=>e.message});
vm.runInContext(fs.readFileSync(require('node:path').join(__dirname,'../web/assets/feedback.js'),'utf8'),ctx);
(async()=>{
assert.equal(ctx.downloadResponseName('attachment; filename="Proyecto-Facultad-2026-II.pdf"','a.pdf'),'Proyecto-Facultad-2026-II.pdf');
assert.equal(ctx.downloadResponseName("attachment; filename*=UTF-8''Educaci%C3%B3n.pdf",'a.pdf'),'Educación.pdf');
assert.equal(ctx.downloadResponseName(null,'a.pdf'),'a.pdf');
assert.equal(ctx.downloadResponseName('attachment; filename="../a.pdf"','a.pdf'),'.._a.pdf');
let result=await ctx.withReadFeedback('Cargando',async()=>{assert.equal(dialog.open,true);return 7});assert.equal(result,7);assert.equal(dialog.open,false);
await assert.rejects(ctx.withReadFeedback('Descargando',async()=>{throw Error('Fallo')}),/Fallo/);assert.equal(dialog.open,false);assert.equal(messages[0],'Fallo');
console.log('Nombre de archivo y ciclo de carga: 10 comprobaciones correctas');
})().catch(e=>{console.error(e);process.exit(1)});
