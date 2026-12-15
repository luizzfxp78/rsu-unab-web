'use strict';
// Browser-side optimization limits upload size. The API always validates again.
const SIGNATURE_INPUT_LIMIT=8*1024*1024, SIGNATURE_OUTPUT_LIMIT=1024*1024;
const signatureEditors=new WeakMap();
async function signatureSource(file){
 if(!file||!file.size||file.size>SIGNATURE_INPUT_LIMIT)throw Error('La firma está vacía o supera 8 MB.');
 const h=new Uint8Array(await file.slice(0,12).arrayBuffer());
 const ext=file.name.split('.').pop().toLowerCase();
 const png=h.length>=8&&[137,80,78,71,13,10,26,10].every((b,i)=>h[i]===b);
 const jpg=h[0]===255&&h[1]===216&&h[2]===255;
 const webp=String.fromCharCode(...h.slice(0,4))==='RIFF'&&String.fromCharCode(...h.slice(8,12))==='WEBP';
 if(!(png&&ext==='png'||jpg&&['jpg','jpeg'].includes(ext)||webp&&ext==='webp'))throw Error('Selecciona una imagen PNG, JPG o WEBP con formato válido.');
 // Reject animated images rather than silently extracting one frame.
 const bytes=new Uint8Array(await file.arrayBuffer()); const view=new DataView(bytes.buffer);
 if(png){for(let p=8;p+12<=bytes.length;){let n=view.getUint32(p);if(String.fromCharCode(...bytes.slice(p+4,p+8))==='acTL')throw Error('La firma debe ser una imagen estática.');if(n>bytes.length-p-12)break;p+=12+n;}}
 if(webp){for(let p=12;p+8<=bytes.length;){let n=view.getUint32(p+4,true),tag=String.fromCharCode(...bytes.slice(p,p+4));if(tag==='ANIM'||tag==='ANMF')throw Error('La firma debe ser una imagen estática.');if(n>bytes.length-p-8)break;p+=8+n+(n%2);}}
 let url=URL.createObjectURL(file);try{let im=new Image();await new Promise((ok,bad)=>{im.onload=ok;im.onerror=()=>bad(Error('No se pudo abrir la imagen de firma.'));im.src=url});if(im.naturalWidth*im.naturalHeight>16000000)throw Error('La firma supera 16 megapíxeles. Reduce la imagen.');return im}finally{URL.revokeObjectURL(url)}
}
const signatureBlob=c=>new Promise((resolve,reject)=>c.toBlob(b=>b?resolve(b):reject(Error('No se pudo convertir la firma.')),'image/png'));
const signatureDataUrl=b=>new Promise((resolve,reject)=>{let r=new FileReader();r.onload=()=>resolve(String(r.result));r.onerror=()=>reject(Error('No se pudo leer la firma optimizada.'));r.readAsDataURL(b)});
async function renderSignature(im,settings={}){
 const w=im.naturalWidth,h=im.naturalHeight;
 const x=Math.floor(w*(settings.left||0)/100),y=Math.floor(h*(settings.top||0)/100);
 const sw=Math.max(1,w-x-Math.floor(w*(settings.right||0)/100)),sh=Math.max(1,h-y-Math.floor(h*(settings.bottom||0)/100));
 let scale=Math.min(1,1200/sw,600/sh),c=document.createElement('canvas');
 while(true){c.width=Math.max(1,Math.round(sw*scale));c.height=Math.max(1,Math.round(sh*scale));let ctx=c.getContext('2d',{willReadFrequently:!!settings.transparent});ctx.imageSmoothingQuality='high';ctx.drawImage(im,x,y,sw,sh,0,0,c.width,c.height);
 if(settings.transparent){let p=ctx.getImageData(0,0,c.width,c.height);for(let i=0;i<p.data.length;i+=4){if(Math.min(p.data[i],p.data[i+1],p.data[i+2])>=248)p.data[i+3]=0;}ctx.putImageData(p,0,0)}
 let b=await signatureBlob(c);if(b.size<=SIGNATURE_OUTPUT_LIMIT)return {blob:b,src:await signatureDataUrl(b),width:c.width,height:c.height};if(Math.min(c.width,c.height)<=1)throw Error('No se pudo reducir la firma a 1 MB.');scale*=.8;
 }
}
function attachSignatureOptimizer(file,preview,status,onUpdate=()=>{}){
 if(signatureEditors.has(file))return signatureEditors.get(file);
 let sequence=0,original=null,result=null,pending=null,settings={},failure=null;
 file.title='PNG, JPG o WEBP · máximo 8 MB y 16 megapíxeles';
 const meta=document.createElement('small');meta.className='signature-image-meta';meta.hidden=true;
 const edit=document.createElement('button');edit.type='button';edit.className='btn tiny signature-image-edit';edit.textContent='Recortar / ajustar fondo';edit.hidden=true;preview.after(meta,edit);
 function clear(){++sequence;original=null;result=null;pending=null;failure=null;settings={};meta.hidden=edit.hidden=true;file.setCustomValidity('')}
 function show(r){const im=document.createElement('img');im.src=r.src;im.alt='Vista previa de firma optimizada';preview.replaceChildren(im);meta.textContent=`${r.width} × ${r.height} px · ${(r.blob.size/1024).toFixed(1)} KB (original: ${(file.files[0].size/1024).toFixed(1)} KB)`;meta.hidden=edit.hidden=false;if(status)status.textContent='Firma optimizada';onUpdate(r)}
 file.addEventListener('change',()=>{clear();const f=file.files[0];if(!f){onUpdate(null);return}let stamp=sequence;if(status)status.textContent='Optimizando firma…';file.setCustomValidity('Espera a que termine la optimización de la firma.');pending=(async()=>{try{const source=await signatureSource(f);const r=await renderSignature(source);if(stamp!==sequence||file.files[0]!==f)return null;original=f;result=r;file.setCustomValidity('');show(r);return r}catch(e){if(stamp!==sequence)return null;failure=e;file.setCustomValidity(e.message);if(status)status.textContent=e.message;preview.textContent=e.message;onUpdate(null);return null}})()});
 edit.onclick=async()=>{if(!original||!result)return;const stamp=sequence;let source;edit.disabled=true;try{source=await signatureSource(original)}catch(e){if(status)status.textContent=e.message;return}finally{edit.disabled=false}if(stamp!==sequence||!file.isConnected)return;let d=document.createElement('dialog');d.className='signature-editor';d.innerHTML='<form><h2>Ajustar firma</h2><p>Recorta solo márgenes. La vista previa es el resultado que se guardará.</p><div class="signature-editor-preview"></div><div class="signature-editor-fields"></div><label><input type="checkbox" name="transparent"> Eliminar fondo casi blanco (opcional)</label><small>Comprueba que no se pierda ningún trazo.</small><div class="signature-editor-message" role="status"></div><div class="formbar"><button type="button" class="btn" data-cancel>Cancelar</button><button type="submit" class="btn primary">Aplicar</button></div></form>';let form=d.querySelector('form'),fields=d.querySelector('.signature-editor-fields'),draft={...settings},candidate=result,job=0;const p=d.querySelector('.signature-editor-preview'),msg=d.querySelector('.signature-editor-message'),apply=d.querySelector('[type=submit]');
 for(const [key,label] of Object.entries({left:'Izquierda',right:'Derecha',top:'Superior',bottom:'Inferior'})){let l=document.createElement('label');l.textContent=label+' (%)';let v=document.createElement('input');v.type='range';v.min=0;v.max=45;v.value=draft[key]||0;let n=document.createElement('span');n.textContent=v.value;l.append(v,n);fields.append(l);v.oninput=()=>{n.textContent=v.value;draft[key]=Number(v.value);refresh()}}
 const toggle=form.elements.transparent;toggle.checked=!!draft.transparent;toggle.onchange=()=>{draft.transparent=toggle.checked;refresh()};
 async function refresh(){let current=++job;apply.disabled=true;try{let r=await renderSignature(source,draft);if(current!==job||!d.isConnected)return;candidate=r;let im=document.createElement('img');im.src=r.src;im.alt='Vista previa del recorte';p.replaceChildren(im);msg.textContent=`${r.width} × ${r.height} px · ${(r.blob.size/1024).toFixed(1)} KB`;apply.disabled=false}catch(e){if(current===job)msg.textContent=e.message}}
 form.onsubmit=e=>{e.preventDefault();if(stamp===sequence&&candidate&&!apply.disabled){settings={...draft};result=candidate;pending=Promise.resolve(candidate);show(candidate)}d.close()};d.querySelector('[data-cancel]').onclick=()=>d.close();d.addEventListener('close',()=>d.remove());document.body.append(d);d.showModal();refresh()};
 const api={clear,complete:()=>!!result&&!failure,read:async()=>{if(!file.files[0])return null;if(pending)await pending;if(failure)throw failure;if(!result)throw Error('No se pudo preparar la firma. Selecciona la imagen nuevamente.');return {filename:'firma.png',mime_type:'image/png',data_base64:result.src.split(',')[1],src:result.src}}};signatureEditors.set(file,api);return api;
}
