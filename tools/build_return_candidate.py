# /// script
# requires-python = ">=3.11"
# dependencies = ["lxml>=5,<7"]
# ///

"""Build an offline TEI return candidate from the two sources in ADR-010.

Run with the catalogue XML, the reviewed editor XML and a new
*.candidate.tei.xml path outside the published docs/ tree. The catalogue
governs the header. Only the editor's responsibility declarations and its
objectId alias are added there. The editor governs the facsimile and text.
"""

from __future__ import annotations

import argparse
import re
from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile

from lxml import etree

TEI_NS = "http://www.tei-c.org/ns/1.0"
TEI = f"{{{TEI_NS}}}"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
SCHEMA = Path(__file__).resolve().parents[1] / "docs/schemas/tei-p5-4.11.0/tei_all.rng"
Element = etree._Element


def _parse(path: Path) -> Element:
    document = etree.parse(
        path, etree.XMLParser(resolve_entities=False, no_network=True)
    )
    if document.docinfo.doctype:
        raise ValueError(f"DTD declarations are unsupported: {path}")
    return document.getroot()


def _one(elements: list[Element], label: str) -> Element:
    if len(elements) != 1:
        raise ValueError(f"Expected one {label}, found {len(elements)}")
    return elements[0]


def _text(element: Element) -> str:
    return "".join(element.itertext()).strip()


def _typed_ids(element: Element, kind: str) -> list[Element]:
    return [node for node in element.iter(TEI + "idno") if node.get("type") == kind]


def _record(catalogue: Element, pid: str) -> Element:
    records = [
        record
        for record in catalogue.iter(TEI + "biblFull")
        if any(_text(node) == pid for node in _typed_ids(record, "PID"))
    ]
    return _one(records, f"catalogue record for PID {pid}")


def _local_targets(
    root: Element, attr: str, target_tag: str, ids: dict[str, Element]
) -> None:
    for source in root.iter():
        for token in (source.get(attr) or "").split():
            if attr == "resp" or token.startswith("#"):
                target = ids.get(token[1:]) if token.startswith("#") else None
                if target is None or target.tag != TEI + target_tag:
                    raise ValueError(
                        f"Unresolved or incompatible @{attr} target: {token}"
                    )


def _check_links(root: Element) -> None:
    ids = {}
    for item in root.iter():
        identifier = item.get(XML_ID)
        if identifier:
            if identifier in ids:
                raise ValueError(f"Duplicate xml:id: {identifier}")
            ids[identifier] = item
    _local_targets(root, "resp", "respStmt", ids)
    _local_targets(root, "facs", "surface", ids)
    for pb in root.iter(TEI + "pb"):
        references = (pb.get("facs") or "").split()
        if len(references) != 1 or not references[0].startswith("#"):
            raise ValueError(
                "Each text page break must identify its local facsimile surface"
            )


def build_candidate(catalogue: Element, editor: Element, object_id: str) -> Element:
    """Join a single selected record and checked editor payload or fail before writing."""
    if not re.fullmatch(r"o_szd\.\d+", object_id):
        raise ValueError(f"Invalid editor objectId: {object_id}")
    if editor.tag != TEI + "TEI":
        raise ValueError("The editor input must be a TEI document")
    if _text(_one(_typed_ids(editor, "objectId"), "editor objectId")) != object_id:
        raise ValueError(f"Editor objectId differs from requested {object_id}")

    pid = object_id.replace("_", ":", 1)
    record = _record(catalogue, pid)
    record_id = record.get(XML_ID)
    if not record_id:
        raise ValueError("The authoritative catalogue record has no xml:id")
    if editor.get(XML_ID) not in (None, record_id):
        raise ValueError(
            "Editor root xml:id conflicts with the authoritative catalogue record"
        )
    editor_header = _one(editor.findall(TEI + "teiHeader"), "editor header")
    if any(part.tag == TEI + "revisionDesc" for part in (*record, *editor_header)):
        raise ValueError(
            "A revisionDesc requires a separate acceptance-status decision"
        )

    candidate = etree.Element(TEI + "TEI", nsmap={None: TEI_NS}, attrib=editor.attrib)
    candidate.set(XML_ID, record_id)
    header = etree.SubElement(candidate, TEI + "teiHeader")
    for part in record:
        header.append(deepcopy(part))

    title = _one(header.findall(f"{TEI}fileDesc/{TEI}titleStmt"), "catalogue titleStmt")
    editor_title = _one(
        editor_header.findall(f"{TEI}fileDesc/{TEI}titleStmt"), "editor titleStmt"
    )
    for declaration in editor_title.findall(TEI + "respStmt"):
        title.append(deepcopy(declaration))

    canonical_id = _one(_typed_ids(header, "PID"), "catalogue PID")
    if _text(canonical_id) != pid:
        raise ValueError(f"Catalogue PID differs from {pid}")
    aliases = _typed_ids(header, "objectId")
    if aliases:
        if _text(_one(aliases, "catalogue objectId")) != object_id:
            raise ValueError("Catalogue objectId differs from the editor objectId")
    else:
        alternate = canonical_id.getparent()
        if alternate is None or alternate.tag != TEI + "altIdentifier":
            raise ValueError("Expected the catalogue PID in an altIdentifier")
        alias = etree.Element(TEI + "altIdentifier")
        etree.SubElement(alias, TEI + "idno", type="objectId").text = object_id
        alternate.addnext(alias)

    for name in ("facsimile", "text"):
        candidate.append(deepcopy(_one(editor.findall(TEI + name), f"editor {name}")))
    _check_links(candidate)
    return candidate


def _publish_once(output: Path, content: bytes) -> None:
    with NamedTemporaryFile(dir=output.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(content)
    try:
        output.hardlink_to(temporary)
    finally:
        temporary.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogue", type=Path, required=True)
    parser.add_argument("--editor", type=Path, required=True)
    parser.add_argument("--object-id", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    output = args.out.resolve()
    published = SCHEMA.parents[2]
    if output.is_relative_to(published) or not output.name.endswith(
        ".candidate.tei.xml"
    ):
        parser.error(
            "Use a new *.candidate.tei.xml path outside the published docs/ tree"
        )
    try:
        candidate = build_candidate(
            _parse(args.catalogue), _parse(args.editor), args.object_id
        )
        schema = etree.RelaxNG(_parse(SCHEMA))
        schema.assertValid(candidate)
        content = etree.tostring(candidate, encoding="UTF-8", xml_declaration=True)
        _publish_once(output, content)
    except (OSError, ValueError, etree.Error) as exc:
        parser.exit(1, f"FEHLER: {exc}\n")
    print(f"OK: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
