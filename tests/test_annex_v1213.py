"""Tests for the collaborator appendix of the two RSU reports."""
from pathlib import Path
import shutil
import pytest
from PIL import Image, ImageDraw
from pypdf import PdfReader
from reportlab.pdfgen import canvas
from app.services.official_annex_pdf import (
    _append_report_collaborators, _exact_person_signature,
    _report_collaborator_records, generate_official_annex_pdf,
)
from app.services.annex_pdf import annex_pdf_fingerprint


def sample(tmp_path, count=18):
    team, files = [], []
    for i in range(count):
        pid = f'p{i}'
        role = 'responsable' if i == 0 else 'corresponsable' if count > 8 and i in (1, 7) else 'colaborador'
        team.append(dict(persona_id=pid, nombre_completo=f'Persona ficticia {i:02d}', rol=role,
                         email_institucional=f'usuario{i}@ejemplo.edu.pe', correo=f'privado{i}@ejemplo.com',
                         codigo_estudiante=f'202600{i:04d}', dni=f'700000{i:02d}'))
        path = tmp_path / f'sig{i}.png'
        image = Image.new('RGB', (500, 150), 'white')
        ImageDraw.Draw(image).line([(10, 110), (90, 20+i), (200, 100), (480, 35)], fill='navy', width=4)
        image.save(path)
        files.append(dict(workflow_file_id=f'f{i}', anexo_numero=2, proposito='firma', persona_firmante_id=pid, archivo_url=str(path)))
    data = dict(duracion_horas=16, actividades_semanales=[dict(semana=i, actividad='Actividad de prueba') for i in range(1,17)], resumen_labores='Resumen', dificultades='Ninguna', oportunidades_logros='Logros', resultados_logros='Resultados', recomendaciones='Recomendaciones', fecha_envio='2026-12-15')
    return dict(titulo='Proyecto ficticio', linea_accion='Extensión', lugar_ejecucion='Barranca', fecha_inicio='2026-08-01', fecha_fin='2026-12-01', equipo=team, anexos={'5':{'contenido':data}, '6':{'contenido':data}}, _archivos_pdf=files)


@pytest.mark.parametrize('number,count', [(5,8),(6,18)])
def test_appendix(tmp_path, number, count):
    p=sample(tmp_path,count)
    out=tmp_path/'test.pdf'
    c=canvas.Canvas(str(out));c.drawString(40,700,'Documento principal');c.save()
    _append_report_collaborators(out,p,number)
    reader=PdfReader(out)
    assert 'Documento principal' in reader.pages[0].extract_text()
    text='\n'.join(x.extract_text() for x in reader.pages[1:])
    assert 'COLABORADORES DEL PROYECTO DE RSU' in text
    collaborators=[x for x in p['equipo'] if x['rol']=='colaborador']
    for person in p['equipo']:
        assert (person['nombre_completo'] in text)==(person['rol']=='colaborador')
    for person in collaborators:
        assert person['email_institucional'] in text
        assert person['codigo_estudiante'] in text
        assert person['dni'] in text
        assert person['correo'] not in text
    assert sum(len(list(page.images)) for page in reader.pages[1:])==len(collaborators)


def test_missing_and_unrelated_signatures(tmp_path):
    p=sample(tmp_path,8)
    p['equipo'][1]['email_institucional']=''
    p['equipo'][1]['codigo_estudiante']=None
    p['_archivos_pdf']=[x for x in p['_archivos_pdf'] if x['persona_firmante_id']!='p1']
    p['_archivos_pdf'].append(dict(p['_archivos_pdf'][0], persona_firmante_id='other', anexo_numero=5))
    assert len(_report_collaborator_records(p,5))==6
    assert _exact_person_signature(p['_archivos_pdf'],'p1') is None
    assert _exact_person_signature(p['_archivos_pdf'],None) is None
    out=tmp_path/'missing.pdf';c=canvas.Canvas(str(out));c.drawString(40,700,'Informe');c.save()
    _append_report_collaborators(out,p,5)
    text=PdfReader(out).pages[-1].extract_text()
    assert 'Firma no disponible' in text and text.count('No registrado')==2
    assert len(list(PdfReader(out).pages[-1].images))==6


@pytest.mark.parametrize('number',[5,6])
def test_fingerprint(tmp_path,number):
    p=sample(tmp_path,8)
    a=annex_pdf_fingerprint(p,number)
    p['_archivos_pdf'][1]['fecha_subida']='2026-12-15'
    assert annex_pdf_fingerprint(p,number)!=a
    b=annex_pdf_fingerprint(p,number)
    p['equipo'][1]['email_institucional']='nuevo@ejemplo.edu.pe'
    assert annex_pdf_fingerprint(p,number)!=b


@pytest.mark.skipif(not shutil.which('libreoffice'),reason='Requires LibreOffice')
@pytest.mark.parametrize('number',[5,6])
def test_actual_pdf(tmp_path,number):
    p=sample(tmp_path,18)
    if number==5:
        p['_archivos_pdf'].append(dict(anexo_numero=5, proposito='evidencia', etiqueta='Evidencia ficticia', archivo_url=p['_archivos_pdf'][0]['archivo_url']))
    out=tmp_path/f'Anexo{number}.pdf'
    assert generate_official_annex_pdf(out,p,number)
    reader=PdfReader(out)
    last=reader.pages[-1].extract_text()
    assert 'COLABORADORES DEL PROYECTO DE RSU' in last
    assert 'Persona ficticia 17' in last
    if number==5:
        assert any('EVIDENCIAS FOTOGRÁFICAS' in page.extract_text() for page in reader.pages[:-1])


def test_long_rows_and_repeated_headers(tmp_path):
    p=sample(tmp_path,18)
    for person in p['equipo']:
        person['apellidos_nombres']=person['nombre_completo']+' Apellidos y nombres largos de prueba'
        person['email_institucional']='cuentainstitucionaldelargalongitudsininterrupciones'+person['persona_id']+'@ejemplo.edu.pe'
    out=tmp_path/'long.pdf';c=canvas.Canvas(str(out));c.drawString(40,700,'Informe');c.save()
    _append_report_collaborators(out,p,6)
    pages=PdfReader(out).pages[1:]
    assert len(pages)>1
    assert all('COLABORADORES DEL PROYECTO DE RSU' in pg.extract_text() and 'CORREO' in pg.extract_text() for pg in pages)
    text='\n'.join(pg.extract_text() for pg in pages)
    assert all(person['nombre_completo'] in text for person in p['equipo'] if person['rol']=='colaborador')


def test_other_annex_fingerprint_unchanged_with_extra_fields(tmp_path):
    p=sample(tmp_path,8)
    baseline=annex_pdf_fingerprint(p,2)
    p['equipo'][1]['apellidos_nombres']='Apellidos Nombres'
    p['equipo'][1]['email_institucional']='nuevo@ejemplo.edu.pe'
    p['equipo'][1]['codigo_estudiante']='99999999'
    assert annex_pdf_fingerprint(p,2)==baseline
