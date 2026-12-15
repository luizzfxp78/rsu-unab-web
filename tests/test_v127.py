"""V12.7 tests with isolated DB/R2 substitutes, no live credentials."""
import ast
import asyncio
import sys
import types
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import pytest
from PIL import Image
from fastapi import HTTPException
from app.services.download_filenames import project_download_filename
from app.services.signature_images import optimize_signature

ROOT = Path(__file__).resolve().parents[1]
EP = ROOT / 'app/api/v1/endpoints'


def functions_from(path, *names, **env):
    tree = ast.parse(path.read_text())
    nodes = [n for n in tree.body if getattr(n, 'name', None) in names]
    for n in nodes:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            n.decorator_list=[]
            n.args.defaults=[]
            n.returns=None
            for a in n.args.args: a.annotation=None
    ns = {'HTTPException': HTTPException, 'Path': Path, **env}
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])), str(path), 'exec'),ns)
    return ns


def sample_png(path):
    Image.new('RGB',(100,50),'white').save(path)
    return path


def signature_namespace(tmp_path, rows, profile):
    import base64
    path = ROOT/'app/services/participant_signatures.py'
    return functions_from(path,'reusable_signature','institutional_signature_path',
        base64=base64,optimize_signature=optimize_signature,
        PURPOSES=('firma',),fetch_all=lambda *a:rows,fetch_one=lambda *a:profile,
        restore=lambda v:Path(v))


def test_personal_profile_signature_used(tmp_path):
    img=sample_png(tmp_path/'new.png')
    ns=signature_namespace(tmp_path, [], {'archivo_url':str(img),'compartir_registradores':False})
    result=ns['reusable_signature']('person',SimpleNamespace(persona_id='person',rol_sistema=''))
    assert result['firma']['person_id']=='person'
    assert result['firma']['mime_type']=='image/png'


def test_stranger_cannot_retrieve_new_profile(tmp_path):
    img=sample_png(tmp_path/'new.png')
    ns=signature_namespace(tmp_path,[],{'archivo_url':str(img),'compartir_registradores':True})
    assert ns['reusable_signature']('person',SimpleNamespace(persona_id='other',rol_sistema=''))=={'firma':None}


def test_existing_registrar_can_use_authorized_updated_profile(tmp_path):
    old=sample_png(tmp_path/'old.png');new=tmp_path/'new.png';Image.new('RGB',(100,50),'navy').save(new)
    ns=signature_namespace(tmp_path,[{'archivo_url':str(old)}],{'archivo_url':str(new),'compartir_registradores':True})
    who=SimpleNamespace(persona_id='other',rol_sistema='')
    import base64
    data=ns['reusable_signature']('person',who)['firma']['data_base64']
    assert Image.open(BytesIO(base64.b64decode(data))).getpixel((0,0))==(0,0,128)
    ns['fetch_one']=lambda *a:{'archivo_url':str(new),'compartir_registradores':False}
    data=ns['reusable_signature']('person',who)['firma']['data_base64']
    assert Image.open(BytesIO(base64.b64decode(data))).getpixel((0,0))==(255,255,255)


def test_institutional_signature_required(tmp_path):
    ns=signature_namespace(tmp_path,[],None)
    check=ns['institutional_signature_path']
    for director in [None,{}, {'firma_url':str(tmp_path/'absent.png')}]:
        with pytest.raises(HTTPException) as e:check(director)
        assert e.value.status_code==400
    img=sample_png(tmp_path/'firma.png')
    assert check({'firma_url':str(img)})==img
    img.write_bytes(b'invalid')
    with pytest.raises(HTTPException):check({'firma_url':str(img)})


def test_project_document_filename():
    db=types.ModuleType('app.db.mysql');db.fetch_one=lambda *args:{'titulo':'Educación / digital','periodo_academico':'2026-II'}
    project=types.ModuleType('app.api.v1.endpoints.project_lifecycle');project._project_faculty=lambda _: 'Facultad de Ingeniería'
    with patch.dict(sys.modules,{'app.db.mysql':db,'app.api.v1.endpoints.project_lifecycle':project}):
        assert project_download_filename('p','.pdf','anexo-2')=='Educacion_digital-Facultad_de_Ingenieria-2026-II-anexo-2.pdf'
        assert project_download_filename('p','.zip','expediente').endswith('2026-II-expediente.zip')


@pytest.mark.parametrize('module',['project_lifecycle','specific_activities','volunteer_workflow'])
def test_direct_certificate_denies_other_account(module):
    ns=functions_from(EP/(module+'.py'),'download_certificate',fetch_one=lambda *a:{'proyecto_id':'project','persona_id':'owner'},_assert_access=lambda *a:True,_can_access=lambda *a:True,_is_admin=lambda *a:True)
    with pytest.raises(HTTPException) as e:ns['download_certificate']('certificate',SimpleNamespace(persona_id='other',rol_sistema='administrador_rsu'))
    assert e.value.status_code==403


def test_execution_requires_resolution():
    ns=functions_from(EP/'project_lifecycle.py','start_execution',_assert_access=lambda *a,**kw:{'etapa_actual':'inicio_ejecucion','estado_flujo':'memorandum_emitido'},fetch_one=lambda q,p: {'ok':1} if 'rsu_project_memorandum' in q else None)
    with pytest.raises(HTTPException) as e:asyncio.run(ns['start_execution']('p',SimpleNamespace(fecha_inicio=None),SimpleNamespace(persona_id='u')))
    assert 'acto resolutivo' in e.value.detail


def test_resolution_rejects_missing_memo():
    ns=functions_from(EP/'project_lifecycle.py','register_resolution',_assert_access=lambda *a,**kw:{'etapa_actual':'pendiente_acta','estado_flujo':'memorandum_emitido'},fetch_one=lambda *a:None)
    with pytest.raises(HTTPException) as e:asyncio.run(ns['register_resolution']('p',None,SimpleNamespace(persona_id='u')))
    assert 'memorándum' in e.value.detail
