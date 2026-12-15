"""Regression tests for official DOCX rendering of Annexes 2 and 3."""
from pathlib import Path
import re
import shutil
import pytest
from docx import Document
from docx.oxml.ns import qn
from PIL import Image, ImageDraw
from app.services.official_annex_pdf import (
    _fill_annex2, _fill_annex3, official_annex_template_path,
    generate_official_annex_pdf,
)


def sample(tmp_path, count=18, budget=True):
    team, files = [], []
    for i in range(count):
        person = f"persona-{i}"
        image = tmp_path / f"firma-{i}.png"
        im = Image.new("RGB", (500, 150), "white")
        ImageDraw.Draw(im).line([(15, 100), (100, 20+i), (200, 100), (480, 35)], fill="navy", width=4)
        im.save(image)
        team.append(dict(persona_id=person, nombre_completo=f"Participante ficticio {i+1:02d}",
            codigo=f"202600{i:04d}", escuela="Ingeniería de Sistemas e Informática",
            correo=f"persona{i}@ejemplo.edu.pe", telefono="900000000",
            rol="responsable" if i==0 else "corresponsable" if i in (1,7) and count>8 else "colaborador"))
        files.append(dict(workflow_file_id=str(i), anexo_numero=2, proposito="firma",
            persona_firmante_id=person, archivo_url=str(image)))
    data = dict(resumen="Resumen de prueba", problematica="Problema de prueba", objetivos="Objetivo de prueba",
        metodologia="Metodología", impacto_social="Impacto social", impacto_estudiantes="Formación",
        poblacion_objetivo="Población", cronograma=[dict(semana=i, actividad=("X"*140 if i%2 else "Actividad de prueba. "*4)) for i in range(1,17)],
        presupuesto=[dict(bien_servicio=f"Material {i}", unidad_medida="Unidad", cantidad=2, costo_unitario=15) for i in range(5)] if budget else [])
    return dict(titulo="Proyecto ficticio", linea_accion="Extensión y divulgación", equipo=team,
        anexos={"2":{"contenido":data}}, _archivos_pdf=files)


@pytest.mark.parametrize("count", [8,18])
def test_annex2_week_widths_and_signers(tmp_path, count):
    project=sample(tmp_path,count)
    doc=Document(official_annex_template_path(2))
    _fill_annex2(doc, project, tmp_path)
    signers=[p for p in project['equipo'] if p['rol'] in ('responsable','corresponsable')]
    assert len(doc.inline_shapes)==len(signers)
    signature_table=doc.tables[-1]
    columns=min(2,len(signers))
    for i,person in enumerate(signers):
        cell=signature_table.cell(i//columns,i%columns)
        assert person['nombre_completo'] in cell.text
        assert len(cell._tc.xpath('.//w:drawing'))==1
    for person in project['equipo']:
        assert person['nombre_completo'] in doc.tables[0].cell(2,1).text
        if person['rol']=='colaborador':
            assert all(person['nombre_completo'] not in c.text for row in signature_table.rows for c in row.cells)
    weeks=[]
    for table in doc.tables[:-1]:
        assert sum(c.width.twips for c in table.columns) <= doc.sections[0].page_width.twips-doc.sections[0].left_margin.twips-doc.sections[0].right_margin.twips
        assert table._tbl.tblPr.find(qn('w:tblpPr')) is None
        for row in table.rows:
            if len(row.cells)>1:
                match=re.match(r'Semana (\d+):',row.cells[1].text)
                if match: weeks.append(int(match.group(1)))
    assert weeks==list(range(1,17))
    assert any('150.00' in row.cells[-1].text for t in doc.tables for row in t.rows)


def test_missing_signature_not_assigned_to_other_person(tmp_path):
    project=sample(tmp_path,8,False)
    project['_archivos_pdf'].pop(0)
    doc=Document(official_annex_template_path(2))
    _fill_annex2(doc,project,tmp_path)
    cell=doc.tables[-1].cell(0,0)
    assert 'Firma no disponible' in cell.text
    assert not cell._tc.xpath('.//w:drawing')
    assert len(doc.inline_shapes)==0
    assert not any('PRESUPUESTO' in c.text for t in doc.tables for r in t.rows for c in r.cells)


@pytest.mark.parametrize('count',[8,18])
def test_annex3_one_row_per_person(tmp_path,count):
    project=sample(tmp_path,count)
    doc=Document(official_annex_template_path(3))
    _fill_annex3(doc,project,tmp_path)
    table=doc.tables[0]
    assert len(table.rows)==4+count
    for i,person in enumerate(project['equipo']):
        row=table.rows[i+4]
        assert row.cells[0].text==str(i+1)
        assert row.cells[1].text==person['nombre_completo']
        assert row.cells[1]._tc.xpath('./w:tcPr/w:tcBorders/w:bottom[@w:val="single"]')


@pytest.mark.skipif(not shutil.which('libreoffice'),reason='Requires LibreOffice')
@pytest.mark.parametrize('number',[2,3])
def test_real_pdf_generation(tmp_path,number,monkeypatch):
    from pypdf import PdfReader
    monkeypatch.setenv('PDF_CONVERTER_ORDER','libreoffice')
    project=sample(tmp_path,18)
    out=tmp_path/f'anexo-{number}.pdf'
    assert generate_official_annex_pdf(out,project,number)
    reader=PdfReader(out)
    text='\n'.join(page.extract_text() or '' for page in reader.pages)
    assert all(f'Participante ficticio {i+1:02d}' in text for i in range(18))
    if number==2:
        assert all(f'Semana {i}:' in text for i in range(1,17))
        assert 'FIRMAS DEL RESPONSABLE Y CORRESPONSABLES' in text
        last=reader.pages[-1].extract_text() or ''
        assert all(p['nombre_completo'] in last for p in project['equipo'] if p['rol']!='colaborador')
        assert all(p['nombre_completo'] not in last for p in project['equipo'] if p['rol']=='colaborador')
        # La plantilla también contiene un recurso gráfico institucional.
        assert sum(im.image.width >= 400 and 3.2 < im.image.width/im.image.height < 3.5
                   for im in reader.pages[-1].images)==3


def test_one_corresponsable(tmp_path):
    project=sample(tmp_path,18)
    project['equipo'][7]['rol']='colaborador'
    doc=Document(official_annex_template_path(2))
    _fill_annex2(doc,project,tmp_path)
    assert len(doc.inline_shapes)==2
    assert len(doc.tables[-1].rows)==1
    assert project['equipo'][7]['nombre_completo'] not in ' '.join(c.text for c in doc.tables[-1].rows[0].cells)


def test_missing_corresponsable_signature(tmp_path):
    project=sample(tmp_path,18)
    project['_archivos_pdf'].pop(1)
    doc=Document(official_annex_template_path(2))
    _fill_annex2(doc,project,tmp_path)
    assert len(doc.inline_shapes)==2
    assert 'Firma no disponible' in doc.tables[-1].cell(0,1).text
    assert not doc.tables[-1].cell(0,1)._tc.xpath('.//w:drawing')


def test_annex2_cache_ignores_collaborator_signature_changes(tmp_path):
    from app.services.annex_pdf import annex_pdf_fingerprint
    project=sample(tmp_path,18)
    before=annex_pdf_fingerprint(project,2)
    project['_archivos_pdf'][3]['fecha_subida']='2026-12-15'
    assert annex_pdf_fingerprint(project,2)==before
    project['_archivos_pdf'][1]['fecha_subida']='2026-12-15'
    assert annex_pdf_fingerprint(project,2)!=before


@pytest.mark.skipif(not shutil.which('libreoffice'),reason='Requires LibreOffice')
def test_real_pdf_student_signer(tmp_path):
    from pypdf import PdfReader
    project=sample(tmp_path,8)
    out=tmp_path/'student.pdf'
    assert generate_official_annex_pdf(out,project,2)
    reader=PdfReader(out)
    last=reader.pages[-1].extract_text() or ''
    assert 'FIRMA DEL RESPONSABLE DEL PROYECTO DE RSU' in last
    assert project['equipo'][0]['nombre_completo'] in last
    assert all(p['nombre_completo'] not in last for p in project['equipo'][1:])
    assert sum(im.image.width >= 400 and 3.2 < im.image.width/im.image.height < 3.5
               for im in reader.pages[-1].images)==1
