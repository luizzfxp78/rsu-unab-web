"""V12.11 isolated tests: no real database or object storage."""
import asyncio
import json
import unittest
from contextlib import contextmanager
from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from fastapi import HTTPException
from pydantic import ValidationError
from test_volunteer_v1210 import sandbox

class Cursor:
    def __init__(self, rows=()):
        self.rows=iter(rows);self.queries=[];self.rowcount=1
    def execute(self,q,p=()):self.queries.append((q,p))
    def fetchone(self):return next(self.rows,None)
    def close(self):pass

class V1211Tests(unittest.TestCase):
    def setUp(self):
        self.env=sandbox('volunteer_criteria','VolunteerCriterionIn','VolunteerEvaluationIn','VolunteerStartIn','VolunteerAdvanceIn','_assignment','_can_retry_initial_memo','_evaluate','_finish_volunteer_approval','_start_volunteer_execution','_reviews')
        self.env['json']=json
        self.admin=SimpleNamespace(persona_id='admin',rol_sistema='administrador_rsu',nombre_completo='Admin de prueba')
        self.director=SimpleNamespace(persona_id='director',rol_sistema='director_rsu',nombre_completo='Dirección de prueba')
        self.other=SimpleNamespace(persona_id='student',rol_sistema='estudiante',nombre_completo='Estudiante')
    def data(self,annex=11,no=None):
        return self.env['VolunteerEvaluationIn'](criterios=[{'clave':k,'cumple':k!=no,'observacion':'Debe precisar el contenido.' if k==no else None} for k in self.env['volunteer_criteria'](annex)])
    def db(self,rows):
        cur=Cursor(rows);conn=SimpleNamespace(cursor=lambda:cur,commit=lambda:None,rollback=lambda:None)
        @contextmanager
        def cm():yield conn
        self.env['get_connection']=cm
        return cur
    def test_result_derived(self):
        self.assertEqual(self.data().resultado,'aprobado');self.assertEqual(self.data(no='objetivo').resultado,'observado')
        self.assertIn('Objetivo',self.data(no='objetivo').observation_summary(11))
    def test_note_required_strict_boolean(self):
        for c in [{'clave':'objetivo','cumple':False,'observacion':'   '},{'clave':'objetivo','cumple':'false'}]:
            with self.assertRaises(ValidationError): self.env['VolunteerCriterionIn'](**c)
    def test_duplicate_criterion(self):
        with self.assertRaises(ValidationError):self.env['VolunteerEvaluationIn'](criterios=[{'clave':'a','cumple':True}]*2)
    def test_shared_permission_and_scope(self):
        calls=[];self.env['fetch_one']=lambda q,p: calls.append((q,p)) or {'assignment_id':'shared'}
        for u in (self.admin,self.director):self.assertEqual(self.env['_assignment']('p',11,u)['assignment_id'],'shared')
        self.assertIsNone(self.env['_assignment']('p',11,self.other));self.assertIn('NOT EXISTS',calls[0][0]);self.assertEqual(calls[0][1],('p',11))
    def test_retry_permission(self):
        p={'proyecto_id':'p','estado_flujo':'voluntariado_en_evaluacion_inicial','revision_inicial':1};self.env['fetch_one']=lambda *a:{'ok':1}
        for u in (self.admin,self.director):self.assertTrue(self.env['_can_retry_initial_memo'](p,u,11))
        self.assertFalse(self.env['_can_retry_initial_memo'](p,self.other,11))
    def test_missing_criterion(self):
        self.env['_assert_access']=lambda *a:{}
        with self.assertRaises(HTTPException) as cm:asyncio.run(self.env['_evaluate']('p',11,self.env['VolunteerEvaluationIn'](criterios=[{'clave':'objetivo','cumple':True}]),self.admin))
        self.assertEqual(cm.exception.status_code,422)
    def eval_setup(self,rows):
        self.env.update(_assert_access=lambda *a:{'titulo':'Prueba'},_assignment=lambda *a:{'assignment_id':'shared','revision':1,'rol_revisor':'director_rsu'},_authority=lambda *a:{},_state_id=lambda x:x,_add_business_days=lambda *a:date(2026,12,18),notify_project_responsibles=AsyncMock(),_payload=lambda *a:{'ok':True},_finish_volunteer_approval=AsyncMock(return_value={'ok':True}))
        return self.db(rows)
    def test_observation_saved_per_criterion(self):
        cur=self.eval_setup([('voluntariado_en_evaluacion_inicial',1,1),('pendiente',1)])
        self.assertTrue(asyncio.run(self.env['_evaluate']('p',11,self.data(no='objetivo'),self.admin))['ok'])
        args=next(p for q,p in cur.queries if 'INSERT INTO rsu_annex_evaluation' in q)
        self.assertEqual(args[4],'admin');self.assertEqual(args[7],1);self.assertEqual(args[11],'administrador_rsu');self.assertTrue(any(c['clave']=='objetivo' and c['observacion'] for c in json.loads(args[5])))
    def test_approval_single_assignment_and_second_stale_rejected(self):
        import sys
        fake=SimpleNamespace(institutional_signature_path=lambda d:None)
        with patch.dict(sys.modules,{'app.services.participant_signatures':fake}):
            cur=self.eval_setup([('voluntariado_en_evaluacion_inicial',1,1),('pendiente',1)])
            asyncio.run(self.env['_evaluate']('p',11,self.data(),self.admin));self.env['_finish_volunteer_approval'].assert_awaited_once();self.assertTrue(any('SET activo=0' in q for q,p in cur.queries))
            cur=self.eval_setup([('voluntariado_en_evaluacion_inicial',1,1),('aprobado',1)])
            with self.assertRaises(HTTPException) as cm:asyncio.run(self.env['_evaluate']('p',11,self.data(),self.director))
            self.assertEqual(cm.exception.status_code,409);self.assertFalse(any('INSERT INTO rsu_annex_evaluation' in q for q,p in cur.queries))
    def test_finish_initial_does_not_wait_for_other_reviewer(self):
        cur=self.db([])
        self.env.update(fetch_one=lambda *a:{'total':1},_issue_memorandum=lambda *a:{'memorandum_id':'memo'},run_in_threadpool=AsyncMock(return_value={'memorandum_id':'memo'}),_state_id=lambda x:x,project_user_ids=lambda *a,**k:[],_authority=lambda *a:None,notify_users=AsyncMock(),_payload=lambda *a:{'ok':True})
        asyncio.run(self.env['_finish_volunteer_approval']('p',11,1,self.admin,{'titulo':'Prueba'}))
        self.assertTrue(any("estado_flujo='voluntariado_memorandum_inicial'" in q for q,p in cur.queries))
        self.env['notify_users'].assert_awaited_once()
    def test_advance_reason(self):
        with self.assertRaises(ValidationError):self.env['VolunteerAdvanceIn'](modalidad='interno',motivo=' '*15)
    def advance_setup(self,rows):
        self.env.update(_assert_access=lambda *a:{'estado_flujo':'voluntariado_memorandum_inicial','titulo':'Prueba'},_new_flow=lambda *a:True,_members=lambda *a:[],_state_id=lambda x:x,notify_project_responsibles=AsyncMock(),notify_admins=AsyncMock(),_payload=lambda *a:{'ok':True})
        return self.db(rows)
    def test_advance_rejects_participant(self):
        with self.assertRaises(HTTPException) as cm:asyncio.run(self.env['_start_volunteer_execution']('p',None,self.other,True))
        self.assertEqual(cm.exception.status_code,403)
    def test_advance_requires_memo_and_records_history(self):
        data=self.env['VolunteerAdvanceIn'](modalidad='interno',fecha_inicio_real='2026-12-15',motivo='Prueba de avance controlado')
        cur=self.advance_setup([('voluntariado_memorandum_inicial',),None])
        with self.assertRaises(HTTPException) as cm:asyncio.run(self.env['_start_volunteer_execution']('p',data,self.admin,True))
        self.assertEqual(cm.exception.status_code,409)
        cur=self.advance_setup([('voluntariado_memorandum_inicial',),('memo',)])
        self.assertTrue(asyncio.run(self.env['_start_volunteer_execution']('p',data,self.admin,True))['ok'])
        args=next(p for q,p in cur.queries if 'INSERT INTO rsu_workflow_history' in q)
        self.assertEqual(args[3],'admin');self.assertIn(data.motivo,args[4]);self.env['notify_project_responsibles'].assert_awaited_once()
    def test_reads_structured_notes(self):
        self.env['fetch_all']=lambda *a:[{'criterios_json':'[{"clave":"objetivo","cumple":false,"observacion":"Aclarar"}]','fecha_revision':'2026-12-15','estado':'observado','revisor':'Admin'}]
        r=self.env['_reviews']('p',11)[0];self.assertEqual(r['criterios'][0]['observacion'],'Aclarar');self.assertEqual(r['resultado'],'observado')
if __name__=='__main__':unittest.main()
