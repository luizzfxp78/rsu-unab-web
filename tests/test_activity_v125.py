"""Isolated unit tests of the exact backend functions (no DB/network required)."""
import ast
import asyncio
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from typing import Literal, Any
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from uuid import uuid4
from fastapi import HTTPException
from pydantic import BaseModel, Field, model_validator, ValidationError
from app.schemas.project_lifecycle import EncodedFileIn

SOURCE = Path(__file__).resolve().parents[1] / 'app/api/v1/endpoints/specific_activities.py'
NAMES = {'ActivitySessionIn','_validate_schedule','_history','ActivityMemberIn','ActivityCreateIn','ActivityClosureIn','ActivityEnrollmentIn','ActivityCertificateIn','_validate_team','_lock_teachers','_today_lima','_active_call','available_enrollments','enroll_activity','start_execution'}

def sandbox():
    tree = ast.parse(SOURCE.read_text())
    nodes = [n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.name in NAMES]
    for n in nodes:
        n.decorator_list=[]
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            n.args.defaults=[] if n.name in ('available_enrollments','enroll_activity','start_execution') else n.args.defaults
            for a in n.args.args: a.annotation=None
            n.returns=None
    ns=globals().copy();exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),str(SOURCE),'exec'),ns)
    ns['_person_type']=lambda person:'docente' if person.startswith('d') else 'estudiante' if person.startswith('e') else 'administrativo'
    return ns

class TestRules(unittest.TestCase):
    def setUp(self): self.n=sandbox(); self.M=self.n['ActivityMemberIn']; self.validate=self.n['_validate_team']
    def members(self,role,n,prefix): return [self.M(persona_id=prefix+str(i),rol=role) for i in range(n)]
    def test_docente_no_collaborators(self): self.assertEqual(self.validate('d-resp',[]),'docente')
    def test_docente_max(self): self.assertEqual(self.validate('d-resp',self.members('corresponsable',8,'d')+self.members('colaborador',40,'e')),'docente')
    def test_docente_limits(self):
        for role,n,prefix in [('corresponsable',9,'d'),('colaborador',41,'e')]:
            with self.assertRaises(HTTPException): self.validate('d-resp',self.members(role,n,prefix))
    def test_student_advisor(self):
        with self.assertRaises(HTTPException): self.validate('e-resp',[])
        self.assertEqual(self.validate('e-resp',self.members('docente_asesor',1,'d')),'estudiante')
    def test_student_max(self):
        a=self.members('docente_asesor',1,'d');self.assertEqual(self.validate('e-resp',a+self.members('colaborador',15,'e')),'estudiante')
        with self.assertRaises(HTTPException): self.validate('e-resp',a+self.members('colaborador',16,'e'))
    def test_duplicate_or_wrong_type(self):
        for members in [[self.M(persona_id='d-resp',rol='corresponsable')],[self.M(persona_id='d1',rol='colaborador')]]:
            with self.assertRaises(HTTPException): self.validate('d-resp',members)
    def test_hours_and_financing(self):
        model=self.n['ActivityCreateIn']; self.assertNotIn('financiamiento',model.model_fields); self.assertNotIn('financiamiento',self.n['ActivityClosureIn'].model_fields)
        self.assertEqual(model.model_fields['horas_totales'].default,16)
        with self.assertRaises(ValidationError): self.n['ActivityCertificateIn'](horas_certificadas=32)
    def test_teacher_lock_conflict(self):
        class Cur:
            def execute(self,q,p): self.q=q
            def fetchall(self): return [('d1','Docente de prueba')] if 'FROM persona' in self.q else [('old-project',)]
        with self.assertRaises(HTTPException) as cm: self.n['_lock_teachers'](Cur(),'d1','docente',[])
        self.assertEqual(cm.exception.status_code,409)
    def test_active_call(self):
        def fetch(q,args): self.assertIn("LOWER(ce.nombre)='abierta'",q);self.assertEqual(args[-1],'call');return None
        self.n['fetch_one']=fetch;self.assertIsNone(self.n['_active_call']('call'))
    def test_enrollment_guards(self):
        for row,members,status in [({'estado_flujo':'actividad_en_evaluacion','abierta':1,'tipo_liderazgo':'docente'},[],409),({'estado_flujo':'actividad_memorandum_emitido','abierta':0,'tipo_liderazgo':'docente'},[],409),({'estado_flujo':'actividad_memorandum_emitido','abierta':1,'tipo_liderazgo':'estudiante'},[{'persona_id':f'e{i}','rol_id':'collab'} for i in range(15)],409),({'estado_flujo':'actividad_memorandum_emitido','abierta':1,'tipo_liderazgo':'docente'},[{'persona_id':'e-me','rol_id':'collab'}],409),({'estado_flujo':'actividad_memorandum_emitido','abierta':1,'tipo_liderazgo':'docente'},[],None)]:
            with self.subTest(row=row,members=len(members)):
                class Cur:
                    def execute(self,q,p): pass
                    def fetchone(self): return row
                    def fetchall(self): return members
                    def close(self): pass
                conn=SimpleNamespace(cursor=lambda **kw:Cur(),commit=lambda:None,rollback=lambda:None)
                @contextmanager
                def get_conn(): yield conn
                self.n.update(get_connection=get_conn,_assert_activity_write_access=lambda u:None,_role_id=lambda r:'collab',_validate_activity_file=lambda f:(b'x','.png'),_store_activity_signatures=lambda *a:None)
                user=SimpleNamespace(persona_id='e-me'); data=SimpleNamespace(firma=SimpleNamespace(workflow_file_id=None,person_id='e-me',label=''))
                if status:
                    with self.assertRaises(HTTPException) as cm: asyncio.run(self.n['enroll_activity']('pid',data,user))
                    self.assertEqual(cm.exception.status_code,status)
                else: self.assertTrue(asyncio.run(self.n['enroll_activity']('pid',data,user))['ok'])

if __name__=='__main__': unittest.main()
