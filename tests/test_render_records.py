"""render_records.py (the template, run as a script) on copies of the sample project's records.

Design D-13, DEC-16, INV-7. No skip marker: LinkML and rdflib are dependencies of the tests.
"""

import subprocess
import sys
from pathlib import Path

import rdflib

from tests.test_check_records import (
    FIXTURE,
    SCHEMA,
    append,
    change,
    copy_set,
    new_driver,
    new_row,
    read_table,
    table,
    write_rows,
    write_table,
)

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/render_records.py"
BASE = "https://example.org/sample/architecture/"
ARCH = rdflib.Namespace("https://github.com/meaningfy-ws/skillery/quality/architecture-records/")


def render(arch: Path, out: Path, python_args: tuple = ()) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, *python_args, str(SCRIPT), str(arch), str(SCHEMA), BASE, str(out)],
        check=False,
        capture_output=True,
        text=True,
    )


def graph_of(out: Path) -> rdflib.Graph:
    graph = rdflib.Graph()
    graph.parse(out, format="turtle")
    return graph


def test_rdf_answers_driver_without_decision(tmp_path):
    out = tmp_path / "records.ttl"
    result = render(FIXTURE, out)
    assert (result.stdout, result.stderr, result.returncode) == ("", "", 0)
    graph = graph_of(out)
    found = {
        str(row[0])
        for row in graph.query(
            "SELECT ?d WHERE { ?d a <%sDriver> . FILTER NOT EXISTS { ?d <%sshapes> ?s } }"
            % (ARCH, ARCH)
        )
    }
    _, rows = read_table(FIXTURE, "drivers.csv")
    assert found == {BASE + r["id"] for r in rows if not r["shapes"]}
    assert (rdflib.URIRef(BASE + "DR-2"), ARCH.shapes, rdflib.URIRef(BASE + "ADR-0001")) in graph


def test_rdf_holds_the_new_relations(tmp_path):
    arch = copy_set(tmp_path)
    write_rows(arch, "nodes.csv", new_row("DN-1", environment="production"))
    write_rows(arch, "stakeholders.csv", new_row("SH-1", expectation="Restarts without data loss"))
    change(arch, "components.csv", "C-1", runs_on="DN-1")
    change(arch, "contracts.csv", "CT-1", guarded_by="XC-1")
    change(arch, "drivers.csv", "DR-5", owned_by="SH-1", priority="1")
    change(
        arch,
        "risks.csv",
        "RK-1",
        kind="risk",
        priority="1",
        measure="Restore from the daily backup",
        concerns="C-1",
        mitigated_by="XC-1",
    )
    out = tmp_path / "records.ttl"
    result = render(arch, out)
    assert (result.stderr, result.returncode) == ("", 0)
    graph = graph_of(out)
    for subject, slot, target in (
        ("C-1", "runs_on", "DN-1"),
        ("DR-5", "owned_by", "SH-1"),
        ("CT-1", "guarded_by", "XC-1"),
        ("RK-1", "concerns", "C-1"),
        ("RK-1", "mitigated_by", "XC-1"),
    ):
        assert (rdflib.URIRef(BASE + subject), ARCH[slot], rdflib.URIRef(BASE + target)) in graph, (
            slot
        )


def test_rdf_screen_serves_use_case(tmp_path):
    arch = copy_set(tmp_path)
    write_rows(arch, "screens.csv", new_row("SC-1", serves="UC-W1"))
    out = tmp_path / "records.ttl"
    result = render(arch, out)
    assert (result.stderr, result.returncode) == ("", 0)
    graph = graph_of(out)
    node = rdflib.URIRef(BASE + "SC-1")
    assert len(list(graph.triples((node, rdflib.RDF.type, None)))) == 1
    assert (node, ARCH.serves, rdflib.URIRef(BASE + "UC-W1")) in graph


def test_rdf_one_node_per_id(tmp_path):
    out = tmp_path / "records.ttl"
    assert render(FIXTURE, out).returncode == 0
    graph = graph_of(out)
    node = rdflib.URIRef(BASE + "DR-7")
    assert len(list(graph.triples((node, rdflib.RDF.type, None)))) == 1
    assert [str(o) for o in graph.objects(node, ARCH.status)][0].endswith("present")
    assert len(list(graph.objects(node, ARCH.status))) == 1


def test_rdf_planned_row_alone(tmp_path):
    arch = copy_set(tmp_path)
    header, rows = read_table(arch, "drivers.csv")
    write_table(
        arch,
        "drivers.csv",
        header,
        [r for r in rows if not (r["id"] == "DR-7" and r["status"] == "present")],
    )
    out = tmp_path / "records.ttl"
    assert render(arch, out).returncode == 0
    graph = graph_of(out)
    node = rdflib.URIRef(BASE + "DR-7")
    assert len(list(graph.triples((node, rdflib.RDF.type, None)))) == 1
    assert [str(o) for o in graph.objects(node, ARCH.status)][0].endswith("planned")


def test_failing_set_exits_1_and_writes_nothing(tmp_path):
    arch = copy_set(tmp_path)
    append(arch, "drivers.csv", id="DR-9", shapes="ADR-0099", **new_driver())
    out = tmp_path / "records.ttl"
    result = render(arch, out)
    assert result.returncode == 1
    assert not out.exists()
    assert len(result.stderr.strip().splitlines()) == 1


def test_missing_linkml_exits_2_and_writes_nothing(tmp_path):
    out = tmp_path / "records.ttl"
    result = render(FIXTURE, out, python_args=("-S",))
    assert result.returncode == 2
    assert not out.exists()


def test_unwritable_out_exits_2(tmp_path):
    result = render(FIXTURE, tmp_path / "missing-folder" / "records.ttl")
    assert result.returncode == 2
    assert len(result.stderr.strip().splitlines()) == 1


def test_rdf_unreadable_table_exits_2(tmp_path):
    arch = copy_set(tmp_path)
    table(arch, "drivers.csv").write_bytes(b"id,title\nDR-1,caf\xe9\n")
    out = tmp_path / "records.ttl"
    result = render(arch, out)
    assert result.returncode == 2
    assert not out.exists()
