"""Builds SHAM3A_AI_PRODUCTION.zip and SHAM3A_AI_TEST.zip from this tree."""
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {".git", "output", "logs", "__pycache__", ".pytest_cache", "database_state"}
PUBLISHING = ("youtube/", "main.py", "core/orchestrator.py", "core/state_store.py", "secrets.example",
              ".github/workflows/production.yml", "tests/test_publishing.py", "tests/test_youtube.py")


def files():
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT).as_posix()
        if path.is_file() and not SKIP & set(path.relative_to(ROOT).parts) and not rel.startswith("data/database/"):
            yield path, rel


def build(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for edition in ("PRODUCTION", "TEST"):
        name = f"SHAM3A_AI_{edition}"
        with zipfile.ZipFile(out / f"{name}.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for path, rel in files():
                if edition == "TEST" and rel.startswith(PUBLISHING):
                    continue
                z.write(path, f"{name}/{rel}")
            if edition == "TEST":
                z.write(ROOT / "scripts/test.yml.template", f"{name}/.github/workflows/test.yml")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "dist")
