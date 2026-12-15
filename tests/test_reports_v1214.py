"""Local SQL/Excel regression with an in-memory fixture, no production credentials."""
import importlib
import sqlite3
import sys
import unittest
from datetime import date
from io import BytesIO
from types import ModuleType, SimpleNamespace
from unittest.mock import patch
from fastapi import HTTPException
from openpyxl import load_workbook

# The actual app uses MySQL; use sqlite for the portable SELECTs and replace
# parameter markers and MySQL date/year/concat functions only for this test.
try:
    import mysql.connector
except ModuleNotFoundError:
    db = ModuleType('app.db.mysql')
    db.fetch_all = db.fetch_one = lambda *a: None
    sys.modules['app.db.mysql'] = db
from app.services import reports_dashboard as reports, report_members as members

class ReportsTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.db.row_factory = sqlite3.Row
        self.db.create_function('CONCAT', -1, lambda *x: ''.join(str(y) for y in x) if all(y is not None for y in x) else None)
        self.db.create_function('YEAR', 1, lambda v: int(v[:4]) if v else None)
        self.db.executescript('''
        CREATE TABLE periodo_academico(periodo_academico_id,nombre,fecha_inicio,fecha_fin,activo);
        INSERT INTO periodo_academico VALUES ('old','2026-I','2026-04-01','2026-07-31',0),('new','2026-II','2026-09-01','2026-12-31',1),('annual','2026-ANUAL','2026-01-01','2026-12-31',0);
        CREATE TABLE proyecto(proyecto_id,titulo,poblacion_objetivo,periodo_academico_id,convocatoria_id,linea_accion_id,estado_id,fecha_presentacion,fecha_creacion,fecha_inicio,fecha_fin);
        INSERT INTO proyecto VALUES ('p1','Proyecto de prueba','20 personas','old','c1','l','ok','2026-05-01','2026-05-01','2026-05-01','2026-07-01'),('p2','Actividad de prueba','30 personas','new','c2','l','ok','2026-10-01','2026-10-01','2026-10-01','2026-10-05'),('p3','Voluntariado de prueba','40 personas','annual','c3','l','ok','2026-10-01','2026-10-01','2026-10-01','2026-10-05'),('deleted','Eliminado','','new','c1','l','ok','2026-10-01','2026-10-01','2026-10-01','2026-10-05');
        CREATE TABLE convocatoria(convocatoria_id,tipo_proyecto_id,periodo_academico_id,fecha_inicio,fecha_limite_presentacion);
        INSERT INTO convocatoria VALUES ('c1','t1','old','2026-04-01','2026-05-01'),('c2','t2','new','2026-09-01','2026-10-01'),('c3','t3','annual','2026-01-01','2026-12-31');
        CREATE TABLE tipo_proyecto(tipo_proyecto_id,nombre); INSERT INTO tipo_proyecto VALUES ('t1','Proyecto RSU'),('t2','Actividades Específicas'),('t3','Voluntariado');
        CREATE TABLE catalogo_estado(catalogo_estado_id,nombre); INSERT INTO catalogo_estado VALUES ('ok','aprobado');
        CREATE TABLE linea_accion(linea_accion_id,codigo,nombre); INSERT INTO linea_accion VALUES ('l','01','Educación');
        CREATE TABLE rol_proyecto(proyecto_id,persona_id,rol_id,activo);
        CREATE TABLE catalogo_rol(rol_id,nombre); INSERT INTO catalogo_rol VALUES ('r','responsable'),('c','colaborador'),('co','corresponsable'),('v','voluntario');
        CREATE TABLE persona(persona_id,nombres,apellidos); INSERT INTO persona VALUES ('a','Ana','Prueba'),('b','José','Núñez'),('c','María','López'),('d','Luis','Prueba');
        INSERT INTO rol_proyecto VALUES ('p1','a','r',1),('p1','b','c',1),('p1','c','co',1),('p1','d','c',0),('p2','d','r',1),('p3','d','r',1),('p3','b','v',1);
        CREATE TABLE docente(persona_id,departamento_academico_id); INSERT INTO docente VALUES ('a','dep');
        CREATE TABLE estudiante(persona_id,departamento_academico_id);
        CREATE TABLE departamento_academico(departamento_academico_id,facultad,activo); INSERT INTO departamento_academico VALUES ('dep','Ingeniería',1),('aff','Salud',1);
        CREATE TABLE rsu_person_affiliation(persona_id,departamento_academico_id); INSERT INTO rsu_person_affiliation VALUES ('d','aff');
        CREATE TABLE administrativo(persona_id,area); CREATE TABLE rsu_authority_profile(persona_id,facultad,activo);
        CREATE TABLE usuario(persona_id,usuario_id); CREATE TABLE rsu_user_system_role(usuario_id,facultad,activo);
        CREATE TABLE rsu_project_workflow(proyecto_id,estado_flujo,fecha_finalizacion,fecha_aprobacion_direccion,eliminado_logico);
        INSERT INTO rsu_project_workflow VALUES ('p1','finalizado','2026-07-01',NULL,0),('deleted','presentado',NULL,NULL,1);
        CREATE TABLE rsu_specific_activity_workflow(proyecto_id,estado_flujo,fecha_aprobacion_final,fecha_aprobacion_inicial); INSERT INTO rsu_specific_activity_workflow VALUES ('p2','actividad_certificada','2026-10-05',NULL);
        CREATE TABLE rsu_volunteer_workflow(proyecto_id,estado_flujo,fecha_aprobacion_final,fecha_aprobacion_inicial); INSERT INTO rsu_volunteer_workflow VALUES ('p3','voluntariado_memorandum_inicial',NULL,'2026-10-01');
        CREATE TABLE evaluacion_proyecto(proyecto_id,fecha_evaluacion,resultado,observaciones);
        CREATE TABLE rsu_annex_evaluation(proyecto_id,observaciones,fecha_evaluacion);
        CREATE TABLE rsu_annex_submission(proyecto_id,contenido_json,es_actual);
        INSERT INTO rsu_annex_submission VALUES ('p3','{"beneficiarios":45}',1);
        ''')
        self.admin=SimpleNamespace(rol_sistema='administrador_rsu',tipo_usuario='administrativo',facultad_asignada=None)
        self.director=SimpleNamespace(rol_sistema='director_rsu',tipo_usuario='administrativo',facultad_asignada=None)
        self.student=SimpleNamespace(rol_sistema=None,tipo_usuario='estudiante',facultad_asignada=None)
        self.patches=[patch.object(reports,'fetch_all',self.fetch),patch.object(members,'fetch_all',self.fetch)]
        for p in self.patches:p.start();self.addCleanup(p.stop)
        self.addCleanup(self.db.close)
    def fetch(self,q,params=()):
        return [dict(r) for r in self.db.execute(q.replace('%s','?').replace('%%','%'),params)]
    def test_all_periods_and_explicit_filter(self):
        self.assertIsNone(reports._resolve_period('')[0]);self.assertIsNone(reports._resolve_period(None)[0]);self.assertIsNone(reports._resolve_period('all')[0]);self.assertEqual(reports._resolve_period('new')[0],'new')
        with self.assertRaises(HTTPException):reports._resolve_period('unknown')
        self.assertEqual({x['proyecto_id'] for x in reports._export_rows(None,None)},{'p1','p2','p3'})
        self.assertEqual({x['proyecto_id'] for x in reports._export_rows('new',None)},{'p2','p3'})
    def test_faculty_affiliation_and_team(self):
        self.assertEqual({x['proyecto_id'] for x in reports._export_rows(None,'Salud')},{'p2','p3'})
        p=reports._export_rows(None,'Ingeniería')[0]
        self.assertEqual(p['colaboradores'],2);self.assertIn('José Núñez - colaborador',p['participantes']);self.assertIn('María López - corresponsable',p['participantes']);self.assertNotIn('Luis',p['participantes'])
    def test_search_role_scope(self):
        for user in (self.admin,self.director):
            row=members.attach_member_search([{'proyecto_id':'p1'}],user)[0]
            self.assertEqual(set(row['equipo_busqueda']),{'Ana Prueba','José Núñez','María López'})
        with patch.object(members,'fetch_all',side_effect=AssertionError('not allowed')):
            self.assertNotIn('equipo_busqueda',members.attach_member_search([{'proyecto_id':'p1'}],self.student)[0])
    def test_excel_rows_and_print_area(self):
        b,name=reports.build_reports_excel(self.admin,period_id='new',faculty='Salud')
        ws=load_workbook(BytesIO(b)).active
        self.assertEqual(ws.max_row,6);self.assertEqual(ws.max_column,12)
        self.assertEqual({ws.cell(i,3).value for i in (5,6)},{'Actividad de prueba','Voluntariado de prueba'})
        self.assertIn('$L$6',str(ws.print_area));self.assertEqual(ws.print_title_rows,'$1:$4')
        self.assertEqual(ws.page_setup.orientation,'landscape')
    def test_access_and_faculty_scope(self):
        with self.assertRaises(HTTPException):reports.build_reports_excel(self.student)
        user=SimpleNamespace(rol_sistema='director_facultad',facultad_asignada='Salud')
        self.assertEqual(reports._resolve_faculty(user,'Ingeniería',['Salud','Ingeniería']),'Salud')
        user.facultad_asignada=None
        with self.assertRaises(HTTPException):reports._resolve_faculty(user,'all',[])
    def test_dashboard_and_excel_share_rows(self):
        counts={'reportes_generados':2,'proyectos_reportados':0}
        with patch.multiple(reports,_summary=lambda *a:counts,_module_summaries=lambda *a:[],_trend=lambda *a:[],_state_distribution=lambda *a:[],_faculty_participation=lambda *a:[],_deadlines=lambda *a:[]):
            data=reports.build_reports_dashboard(self.admin,faculty='Salud',period_id='new')
        self.assertEqual(data['selected_period_id'],'new');self.assertEqual(len(data['rows']),2)
        self.assertEqual({r['titulo'] for r in data['rows']},{'Actividad de prueba','Voluntariado de prueba'})

if __name__=='__main__':unittest.main()
