"""Run the real SZD return candidate and failure cases offline."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from lxml import etree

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

    def test_cli_does_not_change_sources_or_overwrite_candidate(self) -> None:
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
            self.assertNotEqual(
                subprocess.run(call, capture_output=True, check=False).returncode, 0
            )
            self.assertEqual(output.read_bytes(), before_retry)
        self.assertEqual((CATALOGUE.read_bytes(), EDITOR.read_bytes()), original)
