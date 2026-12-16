# /// script
# requires-python = ">=3.11"
# dependencies = ["lxml>=5,<7"]
# ///

"""Build an offline TEI return candidate from the two sources in ADR-010.

Run with the catalogue XML, the reviewed editor XML and a new
*.candidate.tei.xml path outside the published docs/ tree. The catalogue
governs the header. The editor supplies the facsimile, text, responsibility
declarations, objectId alias and any draft revision history. An identical
retry keeps the staged file. The candidate does not record acceptance.

In batch mode, a JSON manifest gives a cases list with object_id, catalogue,
editor and out paths. The report records the input and output hashes and the
outcome for every row. Relative paths are based on the manifest directory.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from collections.abc import Iterable
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

from lxml import etree

TEI_NS = "http://www.tei-c.org/ns/1.0"
TEI = f"{{{TEI_NS}}}"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
SCHEMA = Path(__file__).resolve().parents[1] / "docs/core/schemas/tei-p5-4.11.0/tei_all.rng"
Element = etree._Element


def _parse(path: Path, content: bytes | None = None) -> Element:
    document = etree.parse(
        path if content is None else BytesIO(content),
        etree.XMLParser(resolve_entities=False, no_network=True),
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
    elements: Iterable[Element],
    attr: str,
    ids: dict[str, Element],
    target_tags: tuple[str, ...] = (),
    *,
    local_only: bool = False,
) -> None:
    for source in elements:
        value = source.get(attr)
        if value is None:
            continue
        tokens = value.split()
        if not tokens:
            raise ValueError(f"Unresolved or incompatible @{attr} target: empty")
        for token in tokens:
            if not local_only and not token.startswith("#"):
                continue
            target = ids.get(token[1:]) if token.startswith("#") else None
            if target is None or (target_tags and target.tag not in target_tags):
                raise ValueError(f"Unresolved or incompatible @{attr} target: {token}")


def _check_links(root: Element) -> None:
    ids = {}
    for item in root.iter():
        identifier = item.get(XML_ID)
        if identifier:
            if identifier in ids:
                raise ValueError(f"Duplicate xml:id: {identifier}")
            ids[identifier] = item
    _local_targets(root.iter(), "resp", ids, (TEI + "respStmt",), local_only=True)
    _local_targets(root.iter(), "facs", ids, (TEI + "surface",))
    _local_targets(
        root.iter(),
        "change",
        ids,
        (TEI + "change", TEI + "listChange"),
        local_only=True,
    )
    revision = root.find(f"{TEI}teiHeader/{TEI}revisionDesc")
    if revision is not None:
        _local_targets(
            revision.iter(TEI + "change"),
            "who",
            ids,
            (TEI + "respStmt",),
            local_only=True,
        )
        _local_targets(revision.iter(), "corresp", ids)
        _local_targets(revision.iter(), "source", ids)
        _local_targets(
            (node for node in root.iter() if node.get("change")), "corresp", ids
        )
    for pb in root.iter(TEI + "pb"):
        references = (pb.get("facs") or "").split()
        if len(references) != 1 or not references[0].startswith("#"):
            raise ValueError(
                "Each text page break must identify its local facsimile surface"
            )


def _editor_revision(record: Element, editor_header: Element) -> Element | None:
    if record.find(TEI + "revisionDesc") is not None:
        raise ValueError(
            "A catalogue revisionDesc requires a separate acceptance-status decision"
        )
    revisions = editor_header.findall(TEI + "revisionDesc")
    if not revisions:
        return None
    revision = _one(revisions, "editor revisionDesc")
    if revision.get("status") not in (None, "draft"):
        raise ValueError(
            "A non-draft revisionDesc requires a separate acceptance-status decision"
        )
    return revision


def _merge_editor_roles(title: Element, editor_title: Element) -> None:
    catalogue_roles = {
        role.get(XML_ID): role
        for role in title.findall(TEI + "respStmt")
        if role.get(XML_ID)
    }
    seen = set()
    for role in editor_title.findall(TEI + "respStmt"):
        identifier = role.get(XML_ID)
        if identifier in seen:
            raise ValueError(f"Duplicate xml:id: {identifier}")
        if identifier:
            seen.add(identifier)
        previous = catalogue_roles.get(identifier)
        if previous is None:
            title.append(deepcopy(role))
            continue
        # Keep the catalogue declaration where both inputs already name the same role.
        canonical = etree.tostring(role, method="c14n", exclusive=True)
        if canonical != etree.tostring(previous, method="c14n", exclusive=True):
            raise ValueError(f"Conflicting responsibility declaration: {identifier}")


def build_candidate(catalogue: Element, editor: Element, object_id: str) -> Element:
    """Join one catalogue record and the checked editor payload."""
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
    revision = _editor_revision(record, editor_header)

    candidate = etree.Element(TEI + "TEI", nsmap={None: TEI_NS}, attrib=editor.attrib)
    candidate.set(XML_ID, record_id)
    header = etree.SubElement(candidate, TEI + "teiHeader")
    for part in record:
        header.append(deepcopy(part))

    title = _one(header.findall(f"{TEI}fileDesc/{TEI}titleStmt"), "catalogue titleStmt")
    editor_title = _one(
        editor_header.findall(f"{TEI}fileDesc/{TEI}titleStmt"), "editor titleStmt"
    )
    _merge_editor_roles(title, editor_title)
    if revision is not None:
        header.append(deepcopy(revision))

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


def _stage_relative_evidence(
    candidate: Element,
    editor_dir: Path,
    output_dir: Path,
    *,
    copy_missing: bool,
    reserved: set[Path],
) -> dict[str, str]:
    revision = candidate.find(f"{TEI}teiHeader/{TEI}revisionDesc")
    hashes: dict[str, str] = {}
    pending: dict[Path, bytes] = {}
    if revision is None:
        return hashes
    tokens = {
        token for node in revision.iter() for token in node.get("source", "").split()
    }
    for token in sorted(tokens):
        uri = urlsplit(token)
        if token.startswith("#") or uri.scheme in {"http", "https", "urn"}:
            continue
        # Only an explicitly cited sibling may follow the candidate.
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", token):
            raise ValueError(f"Unsupported relative revision evidence: {token}")
        source = editor_dir / token
        destination = output_dir / token
        if (
            source.resolve().parent != editor_dir
            or destination.resolve().parent != output_dir
            or not source.is_file()
            or source.resolve() in reserved
            or destination.resolve() in reserved
        ):
            raise ValueError(f"Unavailable or reserved revision evidence: {token}")
        source_bytes = source.read_bytes()
        hashes[token] = _hash(source_bytes)
        if destination.is_file() and destination.read_bytes() == source_bytes:
            continue
        if not copy_missing or destination.exists() or destination.is_symlink():
            raise ValueError(
                f"Stage matching revision evidence beside the return: {token}"
            )
        pending[destination] = source_bytes
    # Check all destinations before writing any of the missing evidence.
    for destination, data in pending.items():
        _publish_once(destination, data, kind="revision evidence")
    return hashes


def _publish_once(output: Path, content: bytes, *, kind: str = "return") -> bool:
    with NamedTemporaryFile(dir=output.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(content)
    try:
        output.hardlink_to(temporary)
    except FileExistsError:
        if output.read_bytes() != content:
            raise ValueError(f"Existing {kind} differs: {output}") from None
        return False
    finally:
        temporary.unlink()
    return True


def _hash(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _output_path(path: Path) -> Path:
    output = path.resolve()
    if output.is_relative_to(SCHEMA.parents[2]) or not output.name.endswith(
        ".candidate.tei.xml"
    ):
        raise ValueError(
            "Use a *.candidate.tei.xml path outside the published docs/ tree"
        )
    return output


def _stage_return(
    schema: etree.RelaxNG,
    catalogue: Path,
    editor: Path,
    object_id: str,
    output: Path,
    *,
    copy_evidence: bool = False,
    reserved: set[Path] | None = None,
) -> dict[str, str | dict[str, str]]:
    catalogue_bytes = catalogue.read_bytes()
    editor_bytes = editor.read_bytes()
    candidate = build_candidate(
        _parse(catalogue, catalogue_bytes), _parse(editor, editor_bytes), object_id
    )
    schema.assertValid(candidate)
    content = etree.tostring(candidate, encoding="UTF-8", xml_declaration=True)
    if copy_evidence and output.exists() and output.read_bytes() != content:
        raise ValueError(f"Existing return differs: {output}")
    if reserved is None:
        reserved = {catalogue.resolve(), editor.resolve(), output}
    evidence = _stage_relative_evidence(
        candidate,
        editor.parent.resolve(),
        output.parent,
        copy_missing=copy_evidence,
        reserved=reserved,
    )
    created = _publish_once(output, content)
    return {
        "status": "staged" if created else "reused",
        "catalogue_sha256": _hash(catalogue_bytes),
        "editor_sha256": _hash(editor_bytes),
        "candidate_sha256": _hash(content),
        "evidence_sha256": evidence,
    }


def _manifest_entries(raw: object) -> list[object]:
    if not isinstance(raw, dict) or set(raw) != {"cases"}:
        raise ValueError("Expected a JSON object with a cases list")
    cases = raw["cases"]
    if not isinstance(cases, list) or not cases:
        raise ValueError("Expected a nonempty cases list")
    return cases


def _repeat_report(report: Path, manifest_hash: str) -> None:
    if report.is_relative_to(SCHEMA.parents[2]) or not report.name.endswith(".json"):
        raise ValueError("Use a JSON report outside the published docs/ tree")
    if not report.exists():
        return
    existing = json.loads(report.read_bytes())
    if (
        not isinstance(existing, dict)
        or existing.get("format") != "szd-tei-return-report-v1"
        or existing.get("manifest_sha256") != manifest_hash
    ):
        raise ValueError(f"Existing report belongs to a different run: {report}")


def _write_report(report: Path, payload: dict[str, object]) -> None:
    content = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    with NamedTemporaryFile(dir=report.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(content.encode("utf-8"))
    try:
        temporary.replace(report)
    finally:
        temporary.unlink(missing_ok=True)


def _plan_case(row: object, directory: Path) -> tuple[str, Path, Path, Path]:
    fields = {"object_id", "catalogue", "editor", "out"}
    if not isinstance(row, dict) or set(row) != fields:
        raise ValueError("Expected object_id, catalogue, editor and out in each case")
    if any(not isinstance(row[key], str) or not row[key].strip() for key in fields):
        raise ValueError("Case fields must be nonempty strings")
    object_id = row["object_id"]
    if not re.fullmatch(r"o_szd\.\d+", object_id):
        raise ValueError(f"Invalid editor objectId: {object_id}")
    return (
        object_id,
        (directory / row["catalogue"]).resolve(),
        (directory / row["editor"]).resolve(),
        _output_path(directory / row["out"]),
    )


def _run_manifest(
    schema: etree.RelaxNG,
    schema_hash: str,
    manifest: Path,
    report: Path,
    *,
    copy_evidence: bool = False,
) -> int:
    if report == manifest:
        raise ValueError("The report path must differ from the manifest path")
    manifest_raw = manifest.read_bytes()
    manifest_hash = _hash(manifest_raw)
    rows = _manifest_entries(json.loads(manifest_raw))
    _repeat_report(report, manifest_hash)
    planned = {}
    results: dict[int, dict[str, object]] = {}
    for index, row in enumerate(rows, start=1):
        try:
            planned[index] = _plan_case(row, manifest.parent)
        except (OSError, ValueError) as error:
            results[index] = {"status": "blocked", "error": str(error)}
        if isinstance(row, dict) and isinstance(row.get("object_id"), str):
            results.setdefault(index, {})["object_id"] = row["object_id"]

    ids = Counter(plan[0] for plan in planned.values())
    paths = Counter(plan[3] for plan in planned.values())
    inputs = {path for plan in planned.values() for path in plan[1:3]}
    if report in inputs:
        raise ValueError("The report path must differ from the input paths")
    reserved = inputs | set(paths) | {manifest, report}
    for index, (object_id, catalogue, editor, output) in planned.items():
        row_result = results[index]
        row_result.update(
            {
                "catalogue": str(catalogue),
                "editor": str(editor),
                "candidate": str(output),
            }
        )
        try:
            if ids[object_id] > 1 or paths[output] > 1 or output in inputs:
                raise ValueError(
                    "Each case needs its own object ID and a distinct output path"
                )
            row_result.update(
                _stage_return(
                    schema,
                    catalogue,
                    editor,
                    object_id,
                    output,
                    copy_evidence=copy_evidence,
                    reserved=reserved,
                )
            )
        except (OSError, ValueError, etree.Error) as error:
            row_result.update({"status": "blocked", "error": str(error)})

    cases = [{"row": index, **row} for index, row in sorted(results.items())]
    summary = Counter(row["status"] for row in results.values())
    _write_report(
        report,
        {
            "format": "szd-tei-return-report-v1",
            "manifest": str(manifest),
            "manifest_sha256": manifest_hash,
            "schema_sha256": schema_hash,
            "summary": {key: summary[key] for key in ("staged", "reused", "blocked")},
            "cases": cases,
        },
    )
    print(f"{'WARNUNG' if summary['blocked'] else 'OK'}: {report}")
    return int(bool(summary["blocked"]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogue", type=Path)
    parser.add_argument("--editor", type=Path)
    parser.add_argument("--object-id")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument(
        "--stage-evidence",
        action="store_true",
        help="copy missing cited sibling evidence to the candidate directory",
    )
    args = parser.parse_args()
    single = (args.catalogue, args.editor, args.object_id, args.out)
    if args.manifest is None:
        if not all(single) or args.report is not None:
            parser.error("Supply --catalogue, --editor, --object-id and --out")
    elif any(single) or args.report is None:
        parser.error("Supply --manifest and --report without individual case options")
    try:
        schema_bytes = SCHEMA.read_bytes()
        schema = etree.RelaxNG(_parse(SCHEMA, schema_bytes))
        if args.manifest is not None:
            return _run_manifest(
                schema,
                _hash(schema_bytes),
                args.manifest.resolve(),
                args.report.resolve(),
                copy_evidence=args.stage_evidence,
            )
        output = _output_path(args.out)
        result = _stage_return(
            schema,
            args.catalogue,
            args.editor,
            args.object_id,
            output,
            copy_evidence=args.stage_evidence,
        )
    except (OSError, ValueError, etree.Error) as exc:
        parser.exit(1, f"FEHLER: {exc}\n")
    print(f"{'OK' if result['status'] == 'staged' else 'SKIP'}: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
