import importlib.util
import sys
import types
import unittest
from unittest.mock import patch
from pathlib import Path

class ContentSearchTest(unittest.TestCase):
    def setUp(self):
        db = types.ModuleType("app.db")
        db.rows = lambda *a: []
        app = types.ModuleType("app")
        spec = importlib.util.spec_from_file_location("app.content_search", Path(__file__).resolve().parents[1]/"app/content_search.py")
        self.mod = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"app":app, "app.db":db}):
            spec.loader.exec_module(self.mod)

    def test_literal_and_scope(self):
        with patch.object(self.mod, "rows", side_effect=[[], [{"c":61}]]) as query:
            result = self.mod.search_content(7, 42, "posts", "a%_!", 2)
        sql, params = query.call_args_list[0].args
        self.assertIn("project_members", sql)
        self.assertIn("p.project_id=:pid", sql)
        self.assertIn("p.body", sql)
        self.assertEqual(params["pattern"], "%a!%!_!!%")
        self.assertEqual(params["offset"], 30)
        self.assertEqual(params["uid"], 7)
        self.assertEqual(result["posts_count"], 61)
        self.assertTrue(result["has_more"])

    def test_suggestions_do_not_scan_body(self):
        with patch.object(self.mod, "rows", return_value=[{"id":1}]*6) as query:
            result = self.mod.search_content(7,42,"approval","test",1,suggestions=True)
        for call in query.call_args_list:
            self.assertNotIn(".body", call.args[0])
            self.assertIn("IN ('draft','ready')",call.args[0])
        self.assertEqual(len(result["posts"]),5)
        self.assertTrue(result["has_more"])

if __name__ == "__main__":
    unittest.main()
