import ast
import hashlib
import importlib.util
import json
import sys
import types
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch, Mock

ROOT=Path(__file__).resolve().parents[1]
def load_module():
    app=types.ModuleType("app")
    db=types.ModuleType("app.db")
    db.one=lambda *args:None
    db.rows=lambda *args:[]
    spec=importlib.util.spec_from_file_location("app.web_knowledge",ROOT/"app/web_knowledge.py")
    mod=importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules,{"app":app,"app.db":db}):
        spec.loader.exec_module(mod)
    return mod

def page(items, **kwargs):
    return types.SimpleNamespace(ok=True,status_code=200,data={"data":{"items":items,**kwargs}})
def item(i,kind="post"):
    return {"id":i,"type":kind,"url":f"https://example.com/{i}","title":f"Položka {i}"}

class ExportTest(unittest.TestCase):
    def setUp(self):
        self.m=load_module()
        self.seen=[]
    def consume(self,row):
        self.seen.append(row)
        return 1
    def test_complete_two_pages(self):
        r=self.m.export_pages(page([item(1)],has_more=True,total=2,total_pages=2),
            lambda n:page([item(2)],has_more=False,total=2,total_pages=2),self.consume)
        self.assertTrue(r["complete"]);self.assertEqual(r["items"],2)
    def test_complete_legacy_pages(self):
        r=self.m.export_pages(page([item(1)],pages=1),lambda n:self.fail(),self.consume)
        self.assertTrue(r["complete"])
    def test_cap_no_extra_request(self):
        r=self.m.export_pages(page([item(1)],has_more=True),lambda n:self.fail(),self.consume,max_pages=1)
        self.assertFalse(r["complete"]);self.assertEqual(r["items"],1)
    def test_malformed_and_repeated_pages(self):
        for bad in (page([item(1)],has_more=False,total=2),
                    page([],has_more=True),page([],total=3,has_more=False),
                    page([item(2)]),page([{"id":2,"url":"javascript:alert(1)"}],has_more=False),
                    page([item(2)],has_more=False,total_pages=5)):
            self.assertFalse(self.m.export_pages(bad,lambda n:self.fail(),self.consume)["complete"])
        self.assertFalse(self.m.export_pages(page([item(1)],has_more=True),lambda n:page([item(1)],has_more=False),self.consume)["complete"])
    def test_http_failure_preserves_seen(self):
        r=self.m.export_pages(page([item(1)],has_more=True),lambda n:types.SimpleNamespace(ok=False,status_code=503),self.consume)
        self.assertFalse(r["complete"]);self.assertEqual(r["items"],1)

class CatalogueTest(unittest.TestCase):
    def setUp(self):
        self.m=load_module()
    def test_relevance_query_across_all_rows(self):
        old={"id":1,"title":"Starší článek o lyžování","source_type":"post","url":"https://example.com/1","summary":"Historický obsah"}
        with patch.object(self.m,"rows",return_value=[old]) as query:
            result,matched=self.m.ranked_sources(17,"lyžování",12)
        sql,params=query.call_args.args
        self.assertIn("project_id=:pid",sql);self.assertIn("status='active'",sql)
        self.assertIn("content_body",sql);self.assertIn("ORDER BY relevance DESC",sql)
        self.assertNotIn("LIMIT 80",sql);self.assertEqual(params["t0"],"%lyžování%")
        self.assertEqual(params["pid"],17);self.assertTrue(matched)
        self.assertEqual(result[0]["id"],1)
    def test_search_scope_and_literal_escaping(self):
        with patch.object(self.m,"one",return_value={"c":80}) as count,patch.object(self.m,"rows",return_value=[]) as data:
            r=self.m.search_catalogue(7,42,"a%_!","post",2)
        for sql,params in (count.call_args.args,data.call_args.args):
            self.assertIn("project_members",sql);self.assertIn("pr.user_id=:uid",sql);self.assertIn("k.project_id=:pid",sql)
            self.assertEqual(params["uid"],7);self.assertEqual(params["pid"],42);self.assertEqual(params["q"],"%a!%!_!!%")
        self.assertEqual(data.call_args.args[1]["offset"],30);self.assertTrue(r["has_more"])
    def test_history_reports_states_dates_and_external_limit(self):
        with patch.object(self.m,"rows",side_effect=[[{"title":"Skutečný","status":"published","published_at":"2026-12-01","external_id":"123"}],[{"title":"Koncept","status":"draft","scheduled_at":"2026-12-24"}],[{"title":"Článek","status":"ready"}]]):
            out=self.m.communication_history(17)
        for value in ("published","draft","ready","2026-12-01","2026-12-24","123","externí historie sítí nebyla načtena"):
            self.assertIn(value,out)
    def test_old_snapshot_not_confirmed(self):
        with patch.object(self.m,"one",return_value={"knowledge_synced_at":datetime.now()}),patch.object(self.m,"rows",return_value=[{"source_type":"post","c":400}]):
            self.assertEqual(self.m.source_overview(3)["state"],"unverified")
        with patch.object(self.m,"one",return_value={"knowledge_synced_at":datetime.now()-timedelta(days=3)}),patch.object(self.m,"get_sync_report",return_value={"state":"complete"}),patch.object(self.m,"rows",return_value=[]):
            self.assertEqual(self.m.source_overview(3)["state"],"stale")

def worker_function(name, namespace):
    # Exercise the actual worker implementation without loading production DB
    # settings, media/HTTP clients or secrets.
    tree=ast.parse((ROOT/"app/workers.py").read_text())
    fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name==name)
    module=ast.Module(body=[fn],type_ignores=[])
    exec(compile(module,"workers.py","exec"),namespace)
    return namespace[name]

class WorkerTest(unittest.TestCase):
    def run_sync(self, complete, same=False):
        m=load_module()
        statements=[]
        @contextmanager
        def db():
            yield types.SimpleNamespace(execute=lambda sql,params:statements.append((sql,params)))
        export=page([item(1)],has_more=not complete)
        client=types.SimpleNamespace(ping=lambda:types.SimpleNamespace(ok=True),content_export=lambda page,per_page:export)
        def consume(pid,row,signature):
            signature.append([row["id"],row["url"]])
            return 1
        fingerprint=hashlib.sha256(json.dumps([[1,item(1)["url"]]],ensure_ascii=False,default=str).encode()).hexdigest()
        records,queue=Mock(),Mock()
        ns={"Any":object,"from_connector":lambda c:client,"one":lambda q:{"started":datetime.now()},"export_pages":m.export_pages,"_sync_wp_item":consume,
            "db":db,"text":lambda x:x,"hashlib":hashlib,"json":json,"_record_web_sync":records,"queue_job":queue}
        fn=worker_function("_sync_project_web",ns)
        r=fn({"id":1,"project_id":2},{"id":3,"sync_fingerprint":fingerprint if same else ""},9)
        return r,statements,records,queue
    def test_partial_never_inactivates_or_spends_ai(self):
        r,sql,reports,queue=self.run_sync(False)
        self.assertFalse(r["complete"]);self.assertEqual(sql,[])
        self.assertEqual(reports.call_args.args[1],"partial");queue.assert_not_called()
    def test_complete_only_triggers_profile_if_changed(self):
        r,sql,reports,queue=self.run_sync(True,True)
        self.assertTrue(r["complete"]);self.assertFalse(r["changed"]);queue.assert_not_called()
        self.assertTrue(any("SET status='inactive'" in q for q,_ in sql))
        self.assertEqual(reports.call_args.args[1],"complete")
        _,_,_,queue=self.run_sync(True,False);queue.assert_called_once()
    def test_viewer_rejected_before_connection(self):
        ns={"Any":object,"fresh_key":types.SimpleNamespace(can_edit_local_project=lambda *a:False),
            "_project":Mock(side_effect=AssertionError("must not access"))}
        fn=worker_function("worker_wordpress_sync",ns)
        with self.assertRaises(RuntimeError):
            fn({"user_id":9,"project_id":2})
        ns["_project"].assert_not_called()

if __name__=="__main__":
    unittest.main()
