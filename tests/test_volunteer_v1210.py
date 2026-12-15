"""Isolated regression tests, without a live TiDB or R2 connection."""
import ast
import asyncio
import unittest
from pathlib import Path
from datetime import date
from types import SimpleNamespace
from contextlib import contextmanager
from typing import Any, Literal
from uuid import uuid4
from pydantic import BaseModel, Field, StrictBool, model_validator, ValidationError
from fastapi import HTTPException

SOURCE = Path(__file__).resolve().parents[1]/'app/api/v1/endpoints/volunteer_workflow.py'

def sandbox(*names):
    tree=ast.parse(SOURCE.read_text())
    nodes=[]
    for n in tree.body:
        if getattr(n,'name',None) not in names: continue
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            n.decorator_list=[]
            n.args.defaults=[]
            for arg in n.args.args: arg.annotation=None
            n.returns=None
        nodes.append(n)
    env=globals().copy()
    env['EncodedFileIn']=dict
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),str(SOURCE),'exec'),env)
    return env

def slot(d,a,b): return {'fecha':d,'hora_inicio':a,'hora_fin':b}

class ScheduleTests(unittest.TestCase):
    def setUp(self):
        self.env=sandbox('VolunteerSessionIn','VolunteerMemberIn','VolunteerCreateIn','validate_volunteer_schedule')
        self.model=self.env['VolunteerCreateIn']
        self.base=dict(titulo='Voluntariado de prueba',linea_accion_id='linea',fecha_inicio='2026-12-20',fecha_fin='2026-12-24',beneficiario_institucion='Comunidad',problemas='Problema de prueba',necesidades='Necesidad de prueba',objetivo='Objetivo',actividades='Actividades de prueba')
    def test_exact_16_no_collaborators(self):
        slots=[slot(f'2026-12-{d}','08:00','12:00') for d in range(20,24)]
        obj=self.model(**self.base,horario=slots[::-1]);self.assertEqual(obj.colaboradores,[]);self.assertEqual(obj.horario[0].fecha,date(2026,12,20))
    def test_split_day(self):
        slots=[slot('2026-12-20','08:00','10:00'),slot('2026-12-20','13:00','15:00')]+[slot(f'2026-12-{d}','08:00','12:00') for d in range(21,24)]
        self.assertEqual(len(self.model(**self.base,horario=slots).horario),5)
    def test_daily_minimum(self):
        slots=[slot('2026-12-20','08:00','10:00'),slot('2026-12-21','08:00','22:00')]
        with self.assertRaisesRegex(ValidationError,'mínimo 3 horas'):self.model(**self.base,horario=slots)
    def test_total(self):
        for end in ['15:59','16:01']:
            with self.assertRaisesRegex(ValidationError,'exactamente 16 horas'):self.model(**self.base,horario=[slot('2026-12-20','08:00','16:00'),slot('2026-12-21','08:00',end)])
    def test_overlap(self):
        with self.assertRaisesRegex(ValidationError,'superponerse'):self.model(**self.base,horario=[slot('2026-12-20','08:00','16:00'),slot('2026-12-20','12:00','20:00')])
    def test_outside_dates(self):
        with self.assertRaisesRegex(ValidationError,'fuera'):self.model(**self.base,horario=[slot('2026-12-19','08:00','16:00'),slot('2026-12-21','08:00','16:00')])
    def test_bad_time(self):
        for end in ['08:00','07:00','24:00','8:00']:
            with self.assertRaises(ValidationError):self.model(**self.base,horario=[slot('2026-12-20','08:00',end)])

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.env=sandbox('_enrollment_open','_check_self_enrollment','_new_flow','_assign_reviewers','_assignment','available_volunteer_enrollments','create_volunteer','certify')
        self.user=SimpleNamespace(persona_id='p1',rol_sistema='estudiante')
        self.approved={'estado_flujo':'voluntariado_memorandum_inicial'}
    def test_self_enrollment_no_capacity_gate(self):
        for i in range(100): self.env['_check_self_enrollment'](self.approved,'p1',self.user,False)
    def test_duplicate_and_other_person(self):
        for pid,member,status in [('p1',True,409),('p2',False,403)]:
            with self.assertRaises(HTTPException) as cm:self.env['_check_self_enrollment'](self.approved,pid,self.user,member)
            self.assertEqual(cm.exception.status_code,status)
    def test_not_approved_or_started(self):
        for state in ['voluntariado_en_evaluacion_inicial','voluntariado_observado_inicial','voluntariado_en_ejecucion_interno','voluntariado_certificado']:
            with self.assertRaises(HTTPException) as cm:self.env['_check_self_enrollment']({'estado_flujo':state},'p1',self.user,False)
            self.assertEqual(cm.exception.status_code,409)
    def test_new_and_old(self):
        for content,expected in [({'inscripcion_posterior':True},True),({},False)]:
            self.env['_current_submission']=lambda *a:{'contenido':content};self.assertEqual(self.env['_new_flow']('id'),expected)
    def test_shared_initial_assignment(self):
        queries=[];self.env['_authority']=lambda code:{'persona_id':'director'} if code=='director_rsu' else None
        self.env['_assign_reviewers'](SimpleNamespace(execute=lambda q,p:queries.append((q,p))),'id',11,1,external=False)
        self.assertEqual(len(queries),1);self.assertIn("'director_rsu'",queries[0][0]);self.assertEqual(queries[0][1][-1],'director')
        self.env['fetch_one']=lambda *a:{'ok':True}
        self.assertIsNone(self.env['_assignment']('id',11,self.user))
        self.assertTrue(self.env['_assignment']('id',11,SimpleNamespace(persona_id='admin',rol_sistema='administrador_rsu')))
        self.assertTrue(self.env['_assignment']('id',11,SimpleNamespace(persona_id='director',rol_sistema='director_rsu')))
    def test_available_only_new_approved(self):
        import json
        self.env['_json']=json.loads
        self.env['fetch_all']=lambda *a:[{'proyecto_id':'new','contenido_json':json.dumps({'inscripcion_posterior':True,'horario':[]})},{'proyecto_id':'old','contenido_json':'{}'}]
        self.assertEqual([x['proyecto_id'] for x in self.env['available_volunteer_enrollments'](self.user)],['new'])
    def test_missing_schedule_before_db(self):
        with self.assertRaises(HTTPException) as cm:asyncio.run(self.env['create_volunteer'](SimpleNamespace(horario=[]),self.user))
        self.assertIn('horario',cm.exception.detail)
    def test_certification_hours(self):
        self.env['_assert_access']=lambda *a:{'estado_flujo':'voluntariado_en_certificacion'};self.env['_new_flow']=lambda *a:True
        with self.assertRaises(HTTPException) as cm:asyncio.run(self.env['certify']('id',SimpleNamespace(horas_certificadas=15),self.user))
        self.assertIn('16 horas',cm.exception.detail)

if __name__=='__main__':unittest.main()
