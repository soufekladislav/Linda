import importlib.util
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("build_deploy",ROOT/"scripts/build_deploy.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class PackageTest(unittest.TestCase):
    def test_denied(self):
        for p in ("storage/uploads/a.jpg","storage/sessions/sess_test","tmp/restart.txt",
                  ".env",".env.local",".htaccess","app/old.py.bak-20261006",
                  "app/local.sqlite3","data.sql","app/cache.db","app/__pycache__/x.pyc",
                  "app/archive.zip","unknown/root.txt","../escape"):
            with self.subTest(p=p):
                self.assertTrue(m.forbidden(p))
                self.assertFalse(m.deploy_path(p))
    def test_allowed(self):
        for p in ("app/main.py","assets/library/fresh-widgets/v1/manifest.json","templates/base.html",
                  "scripts/run_worker.py","passenger_wsgi.py","version","DEPLOY.md"):
            self.assertTrue(m.deploy_path(p),p)
        for p in ("tests/test_deploy_package.py","docs/old.md","integration/core.php","sql-0.4.8.0-fresh-key.sql",
                  ".env.example",".htaccess.example","scripts/build_deploy.py"):
            self.assertFalse(m.forbidden(p),p)
            self.assertFalse(m.deploy_path(p),p)
    def test_archive(self):
        with TemporaryDirectory() as d:
            output=Path(d)/"linda.zip"
            n,size=m.build(output)
            with ZipFile(output) as z:
                self.assertEqual(len(z.namelist()),n)
                self.assertTrue(all(m.deploy_path(p) for p in z.namelist()))
                self.assertIn("app/main.py",z.namelist())
                self.assertIn("assets/css/linda-domain.css",z.namelist())
                self.assertIn("templates/dashboard.html",z.namelist())
                self.assertIn("scripts/run_worker.py",z.namelist())
                self.assertIn("version",z.namelist())
                self.assertIsNone(z.testzip())
            self.assertLess(size,2_000_000)

if __name__=="__main__":
    unittest.main()
