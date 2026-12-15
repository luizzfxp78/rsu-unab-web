"""Chromium regression with mock API; no production requests."""
from pathlib import Path
import os,re
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
html=(root/'web/index.html').read_text(); scripts=re.findall(r'<script src="([^"?]+)(?:\?[^" ]*)?" defer></script>',html)
html=re.sub(r'<script src="[^" ]+" defer></script>','',html);html=re.sub(r'<link rel="stylesheet"[^>]+>','',html)
with sync_playwright() as pw:
    exe=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium');browser=pw.chromium.launch(executable_path=exe if Path(exe).exists() else None,args=['--no-sandbox'])
    tab=browser.new_page(viewport={'width':1280,'height':900});tab.set_content(html);tab.add_style_tag(content=re.sub(r'@import[^;]+;','',(root/'web/assets/style.css').read_text()))
    for script in scripts:tab.add_script_tag(path=root/'web'/script)
    tab.evaluate('''() => {user={persona_id:'admin',rol_sistema:'administrador_rsu',nombre_completo:'Admin de prueba'};page='voluntariado';document.querySelector('#app').innerHTML='<main id="content"></main>';const p={proyecto_id:'test',titulo:'Prueba',responsable:'Responsable de prueba',linea_accion:'Educación',periodo_academico:'2026-II',fecha_inicio:'2026-12-20',fecha_fin:'2026-12-24',estado_flujo:'voluntariado_en_evaluacion_inicial'};const d={proyecto:p,inscripcion_posterior:true,responsable:{persona_id:'responsable',nombre_completo:'Responsable de prueba'},anexo_1:{contenido:{domicilio:'Domicilio ficticio',condicion:'Estudiante'}},anexo_11:{contenido:{objetivo:'Objetivo ficticio',actividades:'Actividad ficticia',problemas:'Problema ficticio',horario:[{fecha:'2026-12-20',hora_inicio:'08:00',hora_fin:'12:00'}]}}};activeDetail={kind:'voluntariado',id:'test',p,d};window.sent=[];api=async(path,method,body)=>{if(path.endsWith('catalogo/criterios'))return {'11':{solicitud:'Solicitud',titulo:'Título',objetivo:'Objetivo',horario:'Horario'},'13':{fecha_inicio:'Fechas',semanas:'Jornadas'}};if(path.endsWith('inscripciones-disponibles'))return [{proyecto_id:'test',titulo:'Prueba',objetivo:'No mostrar',responsable:'Prueba',horario:[]}];sent.push({path,method,body});return {}};showDetail=async()=>{};return evaluate('evaluar-inicial')}''')
    assert tab.locator('.eval-card').count()==4
    assert tab.locator('.registered-summary>div').evaluate('(e)=>getComputedStyle(e).gridTemplateColumns.split(" ").length')==1
    for field in ['solicitud','titulo','objetivo','horario']:
        tab.locator(f'[data-criterion="{field}"][value="si"]').check()
    assert tab.locator('#evalApprove').is_enabled()
    tab.locator('[data-criterion="objetivo"][value="no"]').check()
    note=tab.locator('[data-note="objetivo"]');assert note.is_visible() and note.evaluate('(e)=>e.required')
    assert tab.locator('#evalApprove').is_disabled();note.fill('Precisar objetivo');tab.locator('#evalObserve').click();tab.wait_for_function('sent.length===1')
    assert tab.evaluate('sent[0].body.criterios.find(c=>c.clave==="objetivo").observacion')=='Precisar objetivo'
    assert tab.evaluate('sent[0].path')=='/voluntariados/test/evaluar-inicial'
    tab.evaluate('evaluate("evaluar-final")');assert tab.locator('.eval-card').count()==2
    tab.evaluate('''()=>{document.querySelector('#content').innerHTML='<div id="listbody"></div>';return renderAvailableVolunteers()}''')
    assert 'Objetivo' not in tab.locator('#volunteer-offers th').all_inner_texts()
    tab.evaluate('advanceVolunteerStart("test",{},async()=>{})')
    assert tab.locator('#advanceReason').evaluate('(e)=>e.required')
    tab.locator('#advanceReason').fill('Prueba anticipada del inicio');tab.locator('#volunteerAdvanceForm input[type=checkbox]').check();tab.get_by_role('button',name='Confirmar inicio',exact=True).click();tab.wait_for_function('sent.length===2');assert tab.evaluate('sent[1].path')=='/voluntariados/test/adelantar-inicio'
    browser.close();print('Chromium: evaluación inicial/final, columna única, observación por inciso, inscripción y avance excepcional OK')
