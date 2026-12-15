"""Unit tests for schedule validation and the exceptional authorization transition."""
import ast
import asyncio
import unittest
from datetime import date
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4
from pydantic import BaseModel, Field, model_validator, ValidationError
from fastapi import HTTPException
from test_activity_v125 import sandbox

SOURCE=Path(__file__).resolve().parents[1]/'app/api/v1/endpoints/specific_activities.py'

class ScheduleTests(unittest.TestCase):
    def setUp(self):
        self.n=sandbox(); self.model=self.n['ActivityCreateIn']
        self.base=dict(titulo='Actividad de prueba',linea_accion_id='linea',fecha_inicio='2026-12-20',fecha_fin='2026-12-21',lugar_entorno='UNAB',resumen='Descripción de prueba',problematica='Problemática de prueba',objetivo='Objetivo',metodologia='Metodología de prueba',impacto_social='Impacto de prueba',medio_difusion='Web')
        self.slots=[dict(fecha=d,hora_inicio='08:00',hora_fin='16:00') for d in ['2026-12-20','2026-12-21']]
    def test_exact_and_sorted(self):
        model=self.model(**self.base,horario=self.slots[::-1]); self.assertEqual(model.horario[0].fecha,date(2026,12,20))
    def test_wrong_total(self):
        for v in [[], self.slots[:1], [self.slots[0],dict(self.slots[1],hora_fin='16:01')]]:
            with self.assertRaises(ValidationError): self.model(**self.base,horario=v)
    def test_overlap(self):
        with self.assertRaises(ValidationError): self.model(**self.base,horario=[self.slots[0],dict(self.slots[0],hora_inicio='12:00',hora_fin='20:00')])
    def test_outside_dates(self):
        with self.assertRaises(ValidationError): self.model(**self.base,horario=[self.slots[0],dict(self.slots[1],fecha='2026-12-22')])
    def test_time_order_and_format(self):
        for value in ['07:00','24:00','8:00','08:00']:
            with self.assertRaises(ValidationError): self.model(**self.base,horario=[self.slots[0],dict(self.slots[1],hora_fin=value)])
    def test_split_day(self):
        v=[dict(fecha='2026-12-20',hora_inicio='08:00',hora_fin='12:00'),dict(fecha='2026-12-20',hora_inicio='13:00',hora_fin='17:00'),self.slots[1]]
        self.assertEqual(len(self.model(**self.base,horario=v).horario),3)

class AdvanceTests(unittest.TestCase):
    def setUp(self):
        tree=ast.parse(SOURCE.read_text()); nodes=[n for n in tree.body if getattr(n,'name',None) in {'ActivityAdvanceIn','advance_authorization','_history'}];
        for node in nodes:
            node.decorator_list=[]
            if isinstance(node,ast.AsyncFunctionDef):
                node.args.defaults=[]
                for a in node.args.args:a.annotation=None
        self.n=globals().copy();exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),str(SOURCE),'exec'),self.n)
        self.queries=[]; self.commits=[];self.rollbacks=[];self.row=('actividad_memorandum_emitido','2026-12-20');self.memo=('memo',)
        owner=self
        class Cur:
            def execute(self,q,p):self.q=q;owner.queries.append((q,p))
            def fetchone(self):return owner.row if 'SELECT estado_flujo' in self.q else owner.memo
            def close(self):pass
        @contextmanager
        def get_conn():yield SimpleNamespace(cursor=lambda **kw:Cur(),commit=lambda:owner.commits.append(True),rollback=lambda:owner.rollbacks.append(True))
        async def notify(*args,**kwargs):pass
        self.n.update(_user_role=lambda u:u.rol_sistema,_assert_access=lambda p,u:{'titulo':'Prueba'},_state_id=lambda x:x,get_connection=get_conn,_today_lima=lambda:date(2026,12,20),notify_project_responsibles=notify,_activity_payload=lambda p,u:{'ok':True})
    def run_advance(self,role='administrador_rsu'):
        return asyncio.run(self.n['advance_authorization']('pid',self.n['ActivityAdvanceIn'](motivo='Prueba de avance controlado'),SimpleNamespace(persona_id='admin',rol_sistema=role,nombre_completo='Admin')))
    def test_role(self):
        for role in ['director_rsu','docente','estudiante']:
            with self.assertRaises(HTTPException) as cm:self.run_advance(role)
            self.assertEqual(cm.exception.status_code,403)
        self.assertEqual(self.queries,[])
    def test_no_memo_or_wrong_phase(self):
        self.memo=None
        with self.assertRaises(HTTPException):self.run_advance()
        self.memo=('memo',);self.row=('actividad_en_ejecucion','2026-12-20')
        with self.assertRaises(HTTPException):self.run_advance()
        self.assertEqual(self.commits,[])
    def test_success_audit(self):
        self.assertTrue(self.run_advance()['ok']);self.assertTrue(self.commits)
        self.assertTrue(any('FOR UPDATE' in q for q,p in self.queries))
        self.assertTrue(any('rsu_workflow_history' in q and 'Prueba de avance controlado' in p[-1] for q,p in self.queries))
    def test_reason(self):
        with self.assertRaises(ValidationError):self.n['ActivityAdvanceIn'](motivo=' '*15)

if __name__=='__main__':unittest.main()
