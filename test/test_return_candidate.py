"""Run the real SZD return candidate and failure cases offline."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

try:
    from lxml import etree
except ImportError as error:
    raise unittest.SkipTest("lxml is not installed") from error

from tools.build_return_candidate import SCHEMA, TEI, XML_ID, _parse, build_candidate

REPO = Path(__file__).resolve().parents[1]
SPLIT = Path(os.environ.get("SZD_SPLIT_ROOT", REPO.parent / "SZD-split"))
CATALOGUE = (
    SPLIT / "data/Correspondence/konvolute/szd.korrespondenzen.meingast-anna.xml"
)
EDITOR = REPO / "evidence/review/o_szd.1222/o_szd.1222.geprueft.tei.xml"
OBJECT_ID = "o_szd.1222"
PID = "o:szd.1222"


def _canonical(node: etree._Element) -> bytes:
    return etree.tostring(node, method="c14n", exclusive=True)


@unittest.skipUnless(
    CATALOGUE.is_file(),
    "no SZD-split checkout at ../SZD-split or SZD_SPLIT_ROOT",
)
class ReturnCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalogue = _parse(CATALOGUE)
        cls.editor = _parse(EDITOR)

    def test_real_candidate(self) -> None:
        candidate = build_candidate(self.catalogue, self.editor, OBJECT_ID)
        etree.RelaxNG(_parse(SCHEMA)).assertValid(candidate)
        self.assertEqual(candidate.get(XML_ID), "SZDKOR.meingast-anna.B.52")
        self.assertIsNone(candidate.find(f"{TEI}teiHeader/{TEI}revisionDesc"))
        for part in ("facsimile", "text"):
            self.assertEqual(
                _canonical(self.editor.find(TEI + part)),
                _canonical(candidate.find(TEI + part)),
            )
        self.assertEqual(
            [
                node.text
                for node in candidate.iter(TEI + "idno")
                if node.get("type") == "PID"
            ],
            [PID],
        )
        self.assertEqual(
            [
                node.text
                for node in candidate.iter(TEI + "idno")
                if node.get("type") == "objectId"
            ],
            [OBJECT_ID],
        )
        header = deepcopy(candidate.find(TEI + "teiHeader"))
        for declaration in header.iter(TEI + "respStmt"):
            declaration.getparent().remove(declaration)
        alias = next(
            node for node in header.iter(TEI + "idno") if node.get("type") == "objectId"
        )
        container = alias.getparent()
        container.getparent().remove(container)
        record = next(
            node
            for node in self.catalogue.iter(TEI + "biblFull")
            if node.get(XML_ID) == candidate.get(XML_ID)
        )
        self.assertEqual(
            [_canonical(node) for node in header], [_canonical(node) for node in record]
        )

    def test_rejects_unresolved_role(self) -> None:
        editor = deepcopy(self.editor)
        declaration = next(editor.iter(TEI + "respStmt"))
        declaration.getparent().remove(declaration)
        with self.assertRaisesRegex(ValueError, "incompatible @resp target"):
            build_candidate(self.catalogue, editor, OBJECT_ID)

    def test_rejects_missing_facsimile_surface(self) -> None:
        editor = deepcopy(self.editor)
        surface = next(editor.iter(TEI + "surface"))
        surface.getparent().remove(surface)
        with self.assertRaisesRegex(ValueError, "incompatible @facs target"):
            build_candidate(self.catalogue, editor, OBJECT_ID)

    def test_rejects_duplicate_id_across_parts(self) -> None:
        editor = deepcopy(self.editor)
        next(editor.iter(TEI + "surface")).set(XML_ID, "SZDKOR.meingast-anna.B.52")
        with self.assertRaisesRegex(ValueError, "Duplicate xml:id"):
            build_candidate(self.catalogue, editor, OBJECT_ID)

    def test_rejects_mismatched_pid_and_unsupported_status(self) -> None:
        with self.assertRaisesRegex(ValueError, "differs from requested"):
            build_candidate(self.catalogue, self.editor, "o_szd.9999")
        editor = deepcopy(self.editor)
        etree.SubElement(
            editor.find(TEI + "teiHeader"), TEI + "revisionDesc", status="approved"
        )
        with self.assertRaisesRegex(ValueError, "acceptance-status decision"):
            build_candidate(self.catalogue, editor, OBJECT_ID)

    def _with_provenance(self) -> etree._Element:
        editor = deepcopy(self.editor)
        header = editor.find(TEI + "teiHeader")
        revision = etree.SubElement(header, TEI + "revisionDesc", status="draft")
        events = etree.SubElement(
            revision, TEI + "listChange", attrib={XML_ID: "events"}
        )
        reading = etree.SubElement(
            events,
            TEI + "change",
            attrib={
                XML_ID: "reading",
                "who": "#resp-agent-annotation",
                "when": "2026-11-28",
                "status": "proposed",
            },
        )
        reading.text = "Record a transcription proposal on the linked scan."
        etree.SubElement(
            events,
            TEI + "change",
            attrib={
                XML_ID: "check",
                "who": "#resp-editor-review",
                "when": "2026-11-28",
                "corresp": "#reading",
            },
        ).text = "Record the proposal check."
        page_break = next(editor.iter(TEI + "pb"))
        reading.set("facs", page_break.get("facs"))
        page_break.set("change", "#reading")
        return editor

    def test_retains_draft_history_on_the_real_return(self) -> None:
        editor = self._with_provenance()
        candidate = build_candidate(self.catalogue, editor, OBJECT_ID)
        etree.RelaxNG(_parse(SCHEMA)).assertValid(candidate)
        for part in ("facsimile", "text", f"teiHeader/{TEI}revisionDesc"):
            self.assertEqual(
                _canonical(editor.find(TEI + part)),
                _canonical(candidate.find(TEI + part)),
            )
        self.assertEqual(
            candidate.find(f"{TEI}teiHeader/{TEI}revisionDesc").get("status"),
            "draft",
        )

    def test_rejects_incompatible_activity_pointers(self) -> None:
        for attr, value in (
            ("change", "#absent"),
            ("change", "#resp-agent-annotation"),
            ("who", "#absent"),
            ("who", "#reading"),
            ("who", "undocumented"),
            ("corresp", "#absent"),
            ("source", "#absent"),
        ):
            with self.subTest(attr=attr, value=value):
                editor = self._with_provenance()
                node = next(editor.iter(TEI + ("pb" if attr == "change" else "change")))
                node.set(attr, value)
                with self.assertRaisesRegex(ValueError, f"incompatible @{attr} target"):
                    build_candidate(self.catalogue, editor, OBJECT_ID)

    def test_rejects_active_or_ambiguous_authoritative_history(self) -> None:
        editor = self._with_provenance()
        editor.find(f"{TEI}teiHeader/{TEI}revisionDesc").set("status", "active")
        with self.assertRaisesRegex(ValueError, "acceptance-status decision"):
            build_candidate(self.catalogue, editor, OBJECT_ID)
        catalogue = deepcopy(self.catalogue)
        record = next(
            node
            for node in catalogue.iter(TEI + "biblFull")
            if node.get(XML_ID) == "SZDKOR.meingast-anna.B.52"
        )
        etree.SubElement(record, TEI + "revisionDesc")
        with self.assertRaisesRegex(ValueError, "catalogue revisionDesc"):
            build_candidate(catalogue, self.editor, OBJECT_ID)

    def test_merges_identical_roles_and_rejects_conflicting_ones(self) -> None:
        catalogue = deepcopy(self.catalogue)
        record = next(
            node
            for node in catalogue.iter(TEI + "biblFull")
            if node.get(XML_ID) == "SZDKOR.meingast-anna.B.52"
        )
        title = record.find(f"{TEI}fileDesc/{TEI}titleStmt")
        role = deepcopy(next(self.editor.iter(TEI + "respStmt")))
        title.append(role)
        candidate = build_candidate(catalogue, self.editor, OBJECT_ID)
        self.assertEqual(
            [node.get(XML_ID) for node in candidate.iter(TEI + "respStmt")],
            ["resp-agent-annotation", "resp-editor-review"],
        )
        role.find(TEI + "resp").text = "A conflicting catalogue role"
        with self.assertRaisesRegex(
            ValueError, "Conflicting responsibility declaration"
        ):
            build_candidate(catalogue, self.editor, OBJECT_ID)

    def test_cli_binds_relative_evidence_when_staging(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            editor = self._with_provenance()
            next(editor.iter(TEI + "change")).set("source", "receipt.json")
            source = root / "editor.tei.xml"
            source.write_bytes(
                etree.tostring(editor, encoding="UTF-8", xml_declaration=True)
            )
            (root / "receipt.json").write_bytes(b"{}\n")
            (root / "staged").mkdir()
            output = root / "staged" / "o_szd.1222.candidate.tei.xml"
            call = [
                sys.executable,
                str(REPO / "tools/build_return_candidate.py"),
                "--catalogue",
                str(CATALOGUE),
                "--editor",
                str(source),
                "--object-id",
                OBJECT_ID,
                "--out",
                str(output),
            ]
            result = subprocess.run(call, capture_output=True, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Stage matching revision evidence", result.stderr)
            self.assertFalse(output.exists())
            (output.parent / "receipt.json").write_bytes(b'{"different": true}')
            self.assertNotEqual(
                subprocess.run(call, capture_output=True, check=False).returncode, 0
            )
            (output.parent / "receipt.json").write_bytes(b"{}\n")
            subprocess.run(call, check=True, capture_output=True)
            self.assertEqual(
                next(_parse(output).iter(TEI + "change")).get("source"), "receipt.json"
            )

    def test_manifest_reports_every_row_and_resumes_a_partial_run(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            output = root / "staged.candidate.tei.xml"
            duplicate = "duplicate.candidate.tei.xml"
            manifest = root / "manifest.json"
            report = root / "report.json"
            base = {
                "object_id": OBJECT_ID,
                "editor": str(EDITOR),
                "catalogue": str(CATALOGUE),
                "out": output.name,
            }
            rows = [
                base,
                base
                | {
                    "object_id": "o_szd.1083",
                    "out": "missing.candidate.tei.xml",
                    "editor": "missing.xml",
                },
                base | {"object_id": "o_szd.900", "out": duplicate},
                base | {"object_id": "o_szd.901", "out": duplicate},
                None,
            ]
            manifest_bytes = json.dumps({"cases": rows}).encode("utf-8")
            manifest.write_bytes(manifest_bytes)
            command = [
                sys.executable,
                str(REPO / "tools/build_return_candidate.py"),
                "--manifest",
                str(manifest),
                "--report",
                str(report),
            ]
            result = subprocess.run(command, capture_output=True, check=False)
            self.assertEqual(result.returncode, 1)
            first = json.loads(report.read_bytes())
            self.assertEqual(first["summary"], {"staged": 1, "reused": 0, "blocked": 4})
            self.assertEqual([row["row"] for row in first["cases"]], [1, 2, 3, 4, 5])
            self.assertEqual(
                first["manifest_sha256"], hashlib.sha256(manifest_bytes).hexdigest()
            )
            self.assertEqual(
                first["schema_sha256"], hashlib.sha256(SCHEMA.read_bytes()).hexdigest()
            )
            self.assertEqual(
                first["cases"][0]["candidate_sha256"],
                hashlib.sha256(output.read_bytes()).hexdigest(),
            )
            self.assertEqual(
                first["cases"][0]["editor_sha256"],
                hashlib.sha256(EDITOR.read_bytes()).hexdigest(),
            )
            self.assertFalse((root / duplicate).exists())
            retry = subprocess.run(command, capture_output=True, check=False)
            self.assertEqual(retry.returncode, 1)
            second = json.loads(report.read_bytes())
            self.assertEqual(
                second["summary"], {"staged": 0, "reused": 1, "blocked": 4}
            )
            self.assertEqual(
                first["cases"][0]["candidate_sha256"],
                second["cases"][0]["candidate_sha256"],
            )
            original_report = report.read_bytes()
            manifest.write_bytes(b'{"cases":[null]}')
            conflict = subprocess.run(command, capture_output=True, check=False)
            self.assertNotEqual(conflict.returncode, 0)
            self.assertIn(
                b"Existing report belongs to a different run", conflict.stderr
            )
            self.assertEqual(report.read_bytes(), original_report)

    def test_manifest_stages_cited_evidence_and_keeps_existing_files(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            staged = root / "staged"
            staged.mkdir()
            editor = self._with_provenance()
            next(editor.iter(TEI + "change")).set("source", "note.json receipt.json")
            editor_path = root / "editor.tei.xml"
            editor_path.write_bytes(etree.tostring(editor, encoding="UTF-8"))
            evidence = {"note.json": b'{"note":true}', "receipt.json": b"{}"}
            for name, content in evidence.items():
                (root / name).write_bytes(content)
            (root / "unrelated.json").write_bytes(b"{}")
            candidate = staged / "o_szd.1222.candidate.tei.xml"
            manifest = root / "manifest.json"
            manifest.write_text(
                json.dumps(
                    {
                        "cases": [
                            {
                                "object_id": OBJECT_ID,
                                "catalogue": str(CATALOGUE),
                                "editor": str(editor_path),
                                "out": str(candidate),
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            report = staged / "receipt.json"
            command = [
                sys.executable,
                str(REPO / "tools/build_return_candidate.py"),
                "--manifest",
                str(manifest),
                "--report",
                str(report),
                "--stage-evidence",
            ]

            blocked = subprocess.run(command, capture_output=True, check=False)
            self.assertEqual(blocked.returncode, 1)
            self.assertIn(
                "reserved", json.loads(report.read_bytes())["cases"][0]["error"]
            )
            self.assertFalse((staged / "note.json").exists())
            self.assertFalse(candidate.exists())

            actual_report = root / "report.json"
            command[-2] = str(actual_report)
            conflict = subprocess.run(command, capture_output=True, check=False)
            self.assertEqual(conflict.returncode, 1)
            self.assertFalse((staged / "note.json").exists())
            self.assertFalse(candidate.exists())
            self.assertIn("manifest_sha256", json.loads(report.read_bytes()))

            report.unlink()
            subprocess.run(command, capture_output=True, check=True)
            after = json.loads(actual_report.read_bytes())
            self.assertEqual(after["cases"][0]["status"], "staged")
            self.assertEqual(
                after["cases"][0]["evidence_sha256"],
                {
                    name: hashlib.sha256(data).hexdigest()
                    for name, data in evidence.items()
                },
            )
            self.assertEqual(
                {p.name for p in staged.iterdir()}, {*evidence, candidate.name}
            )
            self.assertTrue(
                all(
                    (staged / name).read_bytes() == data
                    for name, data in evidence.items()
                )
            )
            subprocess.run(command, capture_output=True, check=True)
            self.assertEqual(
                json.loads(actual_report.read_bytes())["cases"][0]["status"], "reused"
            )

    def test_cli_resumes_identical_candidates_and_rejects_conflicts(self) -> None:
        original = (CATALOGUE.read_bytes(), EDITOR.read_bytes())
        with tempfile.TemporaryDirectory() as scratch:
            output = Path(scratch) / "o_szd.1222.candidate.tei.xml"
            call = [
                sys.executable,
                str(REPO / "tools/build_return_candidate.py"),
                "--catalogue",
                str(CATALOGUE),
                "--editor",
                str(EDITOR),
                "--object-id",
                OBJECT_ID,
                "--out",
                str(output),
            ]
            subprocess.run(call, check=True, capture_output=True)
            before_retry = output.read_bytes()
            retry = subprocess.run(call, capture_output=True, check=True)
            self.assertTrue(retry.stdout.startswith(b"SKIP:"))
            self.assertEqual(output.read_bytes(), before_retry)
            output.write_bytes(b"conflicting staged file")
            conflict = subprocess.run(call, capture_output=True, check=False)
            self.assertNotEqual(conflict.returncode, 0)
            self.assertIn(b"Existing return differs", conflict.stderr)
            self.assertEqual(output.read_bytes(), b"conflicting staged file")
        self.assertEqual((CATALOGUE.read_bytes(), EDITOR.read_bytes()), original)
