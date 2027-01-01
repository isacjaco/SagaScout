import json

import pytest

from sagascout.utils.importers import GEDCOMImporter, JSONImporter, load_tree


@pytest.fixture
def workspace(tmp_path):
    ws = tmp_path / "workspace"
    ws.mkdir()
    return ws


def test_gedcom_outside_workspace_denied(workspace):
    outside = workspace.parent / "secret.ged"
    outside.write_text("0 HEAD\n")
    with pytest.raises(ValueError, match="Access denied"):
        GEDCOMImporter(workspace_dir=str(workspace)).parse_file(str(outside))


def test_gedcom_inside_workspace_ok(workspace):
    inside = workspace / "family.ged"
    inside.write_text("0 HEAD\n0 TRLR\n")
    result = GEDCOMImporter(workspace_dir=str(workspace)).parse_file(str(inside))
    assert result["individuals"] == []


def test_json_outside_workspace_denied(workspace):
    outside = workspace.parent / "secret.json"
    outside.write_text(json.dumps({"individuals": [], "relationships": []}))
    with pytest.raises(ValueError, match="Access denied"):
        JSONImporter(workspace_dir=str(workspace)).parse_file(str(outside))


def test_json_inside_workspace_ok(workspace):
    inside = workspace / "tree.json"
    inside.write_text(json.dumps({"individuals": [], "relationships": []}))
    result = JSONImporter(workspace_dir=str(workspace)).parse_file(str(inside))
    assert result["source"] == "json"


def test_symlink_escape_denied(workspace):
    outside = workspace.parent / "secret.json"
    outside.write_text(json.dumps({"individuals": [], "relationships": []}))
    link = workspace / "link.json"
    link.symlink_to(outside)
    with pytest.raises(ValueError, match="Access denied"):
        JSONImporter(workspace_dir=str(workspace)).parse_file(str(link))


def test_load_tree_passes_workspace(workspace):
    outside = workspace.parent / "secret.ged"
    outside.write_text("0 HEAD\n")
    with pytest.raises(ValueError, match="Access denied"):
        load_tree(str(outside), workspace_dir=str(workspace))
