"""Browser regression using fictitious report and expedition data."""
from pathlib import Path
import re, os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
html=(root/'web/index.html').read_text();scripts=re.findall(r'<script src="([^"?]+)(?:\?[^" ]*)?" defer></script>',html)
html=re.sub(r'<script src="[^" ]+" defer></script>','',html);html=re.sub(r'<link rel="stylesheet"[^>]+>','',html)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    tab=browser.new_page(viewport={'width':1280,'height':900});tab.set_content(html)
    tab.add_style_tag(content=re.sub(r'@import[^\n]*\n','',(root/'web/assets/style.css').read_text()))
    for script in scripts:tab.add_script_tag(path=root/'web'/script)
    tab.evaluate('''async()=>{user={persona_id:'a',rol_sistema:'administrador_rsu',tipo_usuario:'administrativo'};page='reportes';document.querySelector('#app').innerHTML='<div class="shell"><aside class="sidebar">Navegación</aside><main class="workspace"><header class="topbar">Cabecera</header><div class="content" id="content"></div></main></div>';window.requests=[];window.printed=0;window.print=()=>printed++;window.fail=false;window.baseRows=[{proyecto_id:'p1',titulo:'Proyecto de prueba',participantes:'Ana Prueba - responsable\\nJosé Núñez - colaborador',facultad:'Ingeniería',periodo_academico:'2026-I',tipo:'Proyecto RSU',linea_accion:'Educación',estado_flujo:'finalizado',aprobacion:'Aprobado',colaboradores:1,beneficiarios:20,observaciones:''},{proyecto_id:'p2',titulo:'Actividad de prueba',participantes:'María López - responsable',facultad:'Salud',periodo_academico:'2026-II',tipo:'Actividades específicas',linea_accion:'Educación',estado_flujo:'actividad_certificada',aprobacion:'Aprobado',colaboradores:0,beneficiarios:30,observaciones:''}];api=async path=>{requests.push(path);if(fail)throw Error('Error simulado');let q=new URLSearchParams(path.split('?')[1]),f=q.get('facultad'),p=q.get('periodo_academico_id'),rows=baseRows.filter(r=>(f==='all'||r.facultad===f)&&(p==='all'||r.periodo_academico===p));return {faculties:['Ingeniería','Salud'],periods:[{periodo_academico_id:'2026-I',nombre:'2026-I'},{periodo_academico_id:'2026-II',nombre:'2026-II'}],selected_faculty:f,selected_period_id:p,selected_period_name:p==='all'?'Todos los ciclos':p,rows,counts:{reportes_generados:rows.length,proyectos_reportados:rows.filter(x=>x.tipo==='Proyecto RSU').length,horas_rsu_acumuladas:16,certificados_emitidos:1},module_distribution:[],faculty_participation:[]}};download=async path=>requests.push(path);await renderReports(seq)}''')
    assert tab.locator('#reportbody tbody tr').count()==2
    assert 'José Núñez' in tab.locator('#reportbody tbody').inner_text()
    assert 'periodo_academico_id=all' in tab.evaluate('requests[0]')
    tab.locator('#rp').select_option('2026-II');tab.wait_for_function('records.length===1 && records[0].proyecto_id==="p2"')
    assert 'Actividad de prueba' in tab.locator('#reportbody tbody').inner_text()
    tab.get_by_role('button',name='Exportar Excel').click();tab.wait_for_function('requests.some(x=>x.includes("exportar-excel")&&x.includes("2026-II"))')
    tab.get_by_role('button',name='Imprimir reporte').click();assert tab.evaluate('printed')==1
    tab.emulate_media(media='print');assert not tab.locator('.sidebar').is_visible();assert tab.locator('#reportbody tbody').is_visible()
    from io import BytesIO
    from pypdf import PdfReader
    printed_pdf=tab.pdf(prefer_css_page_size=True, print_background=True)
    printed_text=' '.join(p.extract_text() or '' for p in PdfReader(BytesIO(printed_pdf)).pages)
    assert 'Actividad de prueba' in printed_text and 'María López' in printed_text and 'Proyecto de prueba' not in printed_text,printed_text
    tab.emulate_media(media='screen');tab.evaluate('fail=true');tab.locator('#rp').select_option('2026-I');tab.wait_for_selector('#reportRetry');assert tab.get_by_role('button',name='Exportar Excel').is_disabled()
    tab.evaluate('fail=false');tab.locator('#reportRetry').click(timeout=3000);tab.wait_for_function('records.length===1 && records[0].proyecto_id==="p1"')
    for role in ['administrador_rsu','director_rsu']:
        for page_name in ['proyectos','actividades','voluntariado']:
            result=tab.evaluate('''([role,p])=>{user.rol_sistema=role;page=p;filter={q:'nunez jose',facultad:'Ingeniería'};return applyFilters([{titulo:'Proyecto',facultad:'Ingeniería',responsable:'Ana',equipo_busqueda:['José Núñez']},{titulo:'Otra',facultad:'Salud',responsable:'Ana',equipo_busqueda:['José Núñez']},{titulo:'Separados',facultad:'Ingeniería',equipo_busqueda:['José Pérez','Ana Núñez']}]).map(x=>x.titulo)}''',[role,page_name]);assert result==['Proyecto'],result
    browser.close()
print('Chromium: reportes, filtros, Excel, impresión, reintento y búsqueda por integrantes en los dos roles y tres modalidades OK')
