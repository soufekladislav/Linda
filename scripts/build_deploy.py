"""Build the update ZIP from tracked application sources only, never from storage."""
from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path, PurePosixPath
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
APP_DIRS = {"app", "assets", "templates", "scripts"}
APP_ROOT_FILES = {"passenger_wsgi.py", "startup.py", "requirements.txt", "version", "DEPLOY.md"}
SOURCE_ROOT_FILES = APP_ROOT_FILES | {".env.example", ".htaccess.example", ".gitignore", ".gitattributes",
                                    "README.md", "FRESH-ARCHITECTURE.md", "passenger_wsgi.fastapi.py"}
SOURCE_DIRS = APP_DIRS | {".github", "docs", "integration", "tests"}
DENIED_DIRS = {"storage", "tmp", "uploads", "logs", "backups", "backup", "diagnostics", "sessions",
               "dist", "build", "venv", ".venv", "__pycache__", ".pytest_cache", ".git", ".cache"}
DENIED_SUFFIXES = {".db", ".sqlite", ".sqlite3", ".dump", ".zip", ".tar", ".gz", ".tgz", ".7z",
                   ".rar", ".log", ".old", ".orig", ".bak", ".swp", ".pyc", ".pyo"}

def forbidden(path: str) -> bool:
    p = PurePosixPath(path)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        return True
    lower = [s.lower() for s in p.parts]
    if any(s in DENIED_DIRS for s in lower[:-1]):
        return True
    name = lower[-1]
    if name.startswith(".env") and path != ".env.example":
        return True
    if name == ".htaccess" or name.startswith("sess_"):
        return True
    if p.suffix.lower() in DENIED_SUFFIXES or any(x in name for x in (".bak-", ".sqlite-", ".sqlite3-", ".db-", ".log.")):
        return True
    if p.suffix.lower() == ".sql":
        return not bool(re.fullmatch(r"sql-\d+(?:\.\d+){3}-[a-z0-9-]+\.sql",path))
    return not (path in SOURCE_ROOT_FILES or p.parts[0] in SOURCE_DIRS)

def deploy_path(path: str) -> bool:
    p=PurePosixPath(path)
    return not forbidden(path) and (path in APP_ROOT_FILES or (p.parts[0] in APP_DIRS and path != "scripts/build_deploy.py"))

def tracked_paths() -> list[str]:
    return [p.decode("utf-8") for p in subprocess.check_output(["git","ls-files","-z"],cwd=ROOT).split(b"\0") if p]

def build(output: Path) -> tuple[int,int]:
    paths=tracked_paths()
    rejected=[p for p in paths if forbidden(p)]
    if rejected:
        raise SystemExit(f"Repository check failed: {len(rejected)} disallowed tracked paths. Review locally; no runtime paths printed.")
    selected=sorted(p for p in paths if deploy_path(p))
    if not APP_ROOT_FILES.issubset(selected):
        raise SystemExit("Required deployment entrypoints missing.")
    for name in selected:
        p=ROOT/name
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(ROOT):
            raise SystemExit("Unexpected missing or linked file in deployment sources.")
    output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(output,"w",compression=ZIP_DEFLATED,compresslevel=9) as z:
        for name in selected:
            z.write(ROOT/name,name)
    with ZipFile(output) as z:
        if z.testzip() is not None or z.namelist()!=selected:
            raise SystemExit("Archive validation failed.")
    return len(selected),output.stat().st_size

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    version=(ROOT/"version").read_text().strip()
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){2,3}",version):
        raise SystemExit("Invalid version.")
    output=args.output or ROOT/"dist"/f"linda-production-{version}.zip"
    count,size=build(output)
    print(f"Verified package: {output.name}; {count} files; {size} bytes")

if __name__=="__main__":
    main()
