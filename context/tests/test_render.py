import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
import render

MANIFEST = {"schemaVersion": 1, "product": "8i", "role": "product-source",
            "summary": "Identity, work orders and receipts for AI agents.", "audience": ["engineers"],
            "surfaces": {"pages": "https://example.org/", "wiki": True},
            "related": [{"repo": "re8ch/agent-town", "relation": "tenant showcase"}],
            "sources": [{"kind": "capabilities", "path": "caps.json"}]}


def setup(tmp, readme="# Title\n\nBody text.\n"):
    (tmp / ".github").mkdir()
    (tmp / ".github/context.json").write_text(json.dumps(MANIFEST))
    (tmp / "caps.json").write_text(json.dumps({"blocks": [{"id": "workflows", "state": "in progress"}]}))
    (tmp / "README.md").write_text(readme)


def run(tmp):
    return render.main(["--repo", "8iops/x", "--root", str(tmp), "--offline", "--today", "2026-12-10"])


def test_inserts_after_title_and_is_idempotent(tmp_path):
    setup(tmp_path)
    assert run(tmp_path) == 0
    first = (tmp_path / "README.md").read_text()
    assert first.startswith("# Title\n\n" + render.START)
    assert "Body text." in first and "`workflows`" in first and "re8ch/agent-town" in first
    assert run(tmp_path) == 0
    assert (tmp_path / "README.md").read_text() == first


def test_replaces_only_the_block(tmp_path):
    setup(tmp_path, f"# T\n{render.START}\nold\n{render.END}\n\nKeep me.\n")
    run(tmp_path)
    text = (tmp_path / "README.md").read_text()
    assert "old" not in text and "Keep me." in text and text.count(render.START) == 1


def test_rejects_invalid_manifest(tmp_path):
    setup(tmp_path)
    bad = dict(MANIFEST, role="marketing", extra=1)
    (tmp_path / ".github/context.json").write_text(json.dumps(bad))
    assert render.main(["--repo", "8iops/x", "--root", str(tmp_path), "--check"]) == 1


def test_escapes_markdown(tmp_path):
    setup(tmp_path)
    m = dict(MANIFEST, summary="Has <script> and | pipes in it")
    (tmp_path / ".github/context.json").write_text(json.dumps(m))
    run(tmp_path)
    assert "<script>" not in (tmp_path / "README.md").read_text()
