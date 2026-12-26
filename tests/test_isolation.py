import subprocess
import sys

import config


def test_test_runner_never_loads_publishing_code():
    code = ("import sys, run_test; bad = [m for m in sys.modules if m.split('.')[0] == 'youtube' or "
            "m in ('core.orchestrator', 'core.state_store')]; sys.exit(1 if bad else 0)")
    assert subprocess.run([sys.executable, "-c", code], cwd=config.ROOT).returncode == 0


def test_test_edition_has_no_publishing_route():
    if (config.ROOT / "youtube").exists():
        return  # production edition
    workflow = (config.ROOT / ".github/workflows/test.yml").read_text(encoding="utf-8")
    workflow = workflow.replace("secrets.GEMINI_API_KEY", "")  # content key, cannot publish
    for word in ("secrets.", "git push", "contents: write", "gh release"):
        assert word not in workflow
