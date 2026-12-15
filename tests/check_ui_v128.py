"""Manual/CI browser regression. Requires Playwright and Chromium (not production dependencies).
Run: python tests/check_ui_v128.py. No requests are sent to production.
"""
from pathlib import Path
import os
import re
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
html = (ROOT / 'web/index.html').read_text(encoding='utf-8')
scripts = re.findall(r'<script src="([^"?]+)(?:\?[^" ]*)?" defer></script>', html)
html = re.sub(r'<script src="[^" ]+" defer></script>', '', html)
html = re.sub(r'<link rel="stylesheet"[^>]+>', '', html)
with sync_playwright() as p:
    exe = os.environ.get('CHROMIUM_PATH', '/usr/bin/chromium')
    browser = p.chromium.launch(executable_path=exe if Path(exe).exists() else None, args=['--no-sandbox'])
    for width, height in [(1280, 900), (390, 844)]:
        page = browser.new_page(viewport={'width': width, 'height': height})
        page.set_content(html)
        css=re.sub(r"@import[^;]+;", "", (ROOT / "web/assets/style.css").read_text(encoding="utf-8"))
        page.add_style_tag(content=css)
        for script in scripts:
            page.add_script_tag(path=ROOT / "web" / script)
        page.evaluate("""() => {
            user={persona_id:'test',nombre_completo:'Persona de prueba',tipo_usuario:'Estudiante'};
            document.querySelector('#app').innerHTML='<main id="content"></main><div id="profile-layer"></div>';
            api=async()=>({firma:null});
        }""")
        choosers=[]
        page.on('filechooser', lambda chooser: choosers.append(chooser))
        page.evaluate('profileSignatureEdit()')
        page.locator('.signature-button input').wait_for(state='visible')
        # The file input must be contained by its own label, not the modal.
        assert page.evaluate("""() => { const a=document.querySelector('.signature-button input').getBoundingClientRect(), b=document.querySelector('.signature-button').getBoundingClientRect();return a.left>=b.left-1 && a.right<=b.right+1 && a.top>=b.top-1 && a.bottom<=b.bottom+1; }""")
        page.locator('[name=share]').check()
        assert page.locator('[name=share]').is_checked()
        page.locator('#ownSignatureForm .info').click()
        page.get_by_role('button', name='Cancelar', exact=True).click()
        assert not page.locator('#modal').evaluate('(d)=>d.open')
        assert len(choosers)==0
        page.evaluate('profileSignatureEdit()')
        page.get_by_role('button',name='Cerrar',exact=True).click()
        assert not page.locator('#modal').evaluate('(d)=>d.open')
        page.evaluate('profileSignatureEdit()')
        page.keyboard.press('Escape')
        assert not page.locator('#modal').evaluate('(d)=>d.open')
        assert page.locator('#profile-layer').count()==1
        assert len(choosers)==0
        page.evaluate('profileSignatureEdit()')
        with page.expect_file_chooser() as fc:
            page.locator('.signature-button').click()
        assert len(choosers)==1
        # Simulate cancellation without selecting an actual signature.
        fc.value.set_files([])
        page.get_by_role('button',name='Cancelar',exact=True).click()
        assert not page.locator('#modal').evaluate('(d)=>d.open')
        # Previously saved signature: update is the only control that opens the picker.
        page.evaluate("""() => {api=async()=>({firma:{mime_type:'image/png',data_base64:'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRuoAAAAASUVORK5CYII='}});return profileSignatureEdit()}""")
        page.get_by_text('Firma guardada recuperada',exact=True).wait_for()
        page.locator('[name=share]').check()
        with page.expect_file_chooser() as fc:
            page.locator('#ownSignatureBox').get_by_role('button',name='Actualizar firma',exact=True).click()
        fc.value.set_files([])
        assert len(choosers)==2
        page.get_by_role('button',name='Cancelar',exact=True).click()
        page.evaluate('profileClose()')
        # Actual trace renderer, with fictional data and no network.
        for kind,state in [('proyectos','finalizado'),('actividades','actividad_certificada'),('voluntariado','voluntariado_certificado')]:
            page.evaluate("""([kind,state])=>{const p={proyecto_id:'test',titulo:'Prueba',estado_flujo:state,etapa_actual:'finalizada'};renderStitchTrace(kind,'test',{proyecto:p},p,[],6,[])}""",[kind,state])
            assert page.locator('.tr-step.done').count()==6
            assert page.locator('.tr-progress strong').inner_text()=='100% Completado'
            assert page.locator('.tr-ring span').inner_text()=='100%'
            assert page.locator('.tr-step.done').first.evaluate('(e)=>getComputedStyle(e).backgroundColor')=='rgb(236, 253, 245)'
            page.locator('.tr-step.done').first.click()
            assert page.locator('#tr-phase-description').is_visible()
        page.close()
        print(f'Chromium {width}x{height}: firma, cancelación, Escape, selector y tres flujos completos OK')
    browser.close()
