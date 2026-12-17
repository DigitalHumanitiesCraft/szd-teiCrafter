---
title: Testing
project:
  name: teiCrafter SZD
  repository: https://github.com/DigitalHumanitiesCraft/szd-teiCrafter
status: draft
language: en
created: 2026-10-30
updated: 2026-12-17
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
method:
  name: Promptotyping
  url: https://lisa.gerda-henkel-stiftung.de/digitale_geschichte_pollin
template:
  name: Testing template
  version: 0.3
  url: https://dhcraft.org/Promptotyping/templates/testing.md
related: [specification, design, plan]
---


# Testing

The checks of this repository cover what belongs to the Stefan Zweig Digital edition, its slots, action registry, registers, documents, the services it calls and its published folder, together with the copy of the core it runs on. The behaviour of the editor itself, opening, editing, the text view, checking, saving and data safety, is tested in the teiCrafter repository, whose browser cases run mostly on its copy of this edition ([testing of the core](https://github.com/DigitalHumanitiesCraft/teiCrafter/blob/main/knowledge/testing.md)). The checks of the editor as they ran here before the takeover remain in this document at commit `2db102b`.

## How to run

The checks run from `test/` and need no network, and none needs a server started by hand.

```
cd test && npm install && npx playwright install chromium   # once
npm run unit       # checks of the edition in Node
npm run browser    # browser cases in Chromium, served by the test itself
npm run return     # offline TEI return, needs lxml and SZD-split
npm run check      # all three in this order
```

`npm run return` reads the catalogue checkout at `../SZD-split` beside the repository or at `SZD_SPLIT_ROOT`. The browser cases serve `docs/` on a free local port and answer GAMS and lobid-gnd inside the test from fixed answers. Every other request outside the test server is aborted and fails the case, and so does a console error.

## Checks of the SZD edition

`test/unit/edition.test.mjs` runs in Node.

- Core. `docs/core/` passes its hash list (`tools/core-manifest.mjs`), its version and commit equal `tools/core-source.json`, and `docs/index.html` is the start page of the core.
- Slots. `checkEdition` of the core finds no fault in `docs/edition/edition.js`, the interface language is German, and every file a slot names exists, the template of new documents included.
- Action registry. The core loads `docs/edition/actions.json` with the seven actions and the four letter parts of the edition, each with its element, parent, letter key and marker as [annotation](annotation.md) states them, and refuses none.
- Registers. Both registers in `docs/edition/register/` load, their identifiers are unique and of the form of the holdings, every GND number has the form of a GND identifier, and every `#SZDPER` reference in the documents resolves to an entry.
- Documents. Every document under `docs/data/` is well-formed, carries an object id, is listed in `tools/working-set.json` and has a row in `docs/data/IMPORT.md`.
- Document index. `docs/data/index.json` equals what the core's `buildIndex` produces from the current files and the working set, so a stale index fails.
- Publication boundary. `docs/` holds no knowledge, evidence, notes, test or tool files and no agent instructions, `docs/data/`, `docs/edition/` and `docs/edition/register/` each carry a `NOTICE.md`, and the logo is the only image outside the core.

`test/browser/edition.test.mjs` drives Chromium at 1280 by 800 pixels with real keys.

- Old address, language and facsimile. `?doc=data/o_szd.1222.tei.xml` opens the example letter in the German interface, and its GAMS manifest and first image are requested from the stand-in.
- Unedited save. Saving the example letter without an edit hands over a download with the bytes of the file.
- Annotation of the example letter. A person is marked from the person index, a place through the GND search with its GeoNames link, and a date from „den 4.Januar 1935.“, and the download equals the original plus exactly these three elements.
- Document list. The list shows every document of the index under the four collections, search finds an object id, and the chosen document opens with the facsimile from its own manifest.

`test/test_return_candidate.py` tests the [offline TEI return](#offline-tei-return).

Each check was shown to fail once on a planted fault in a scratch copy, a broken manifest rule, a broken person reference and a changed document index, and the checks added on 2026-12-17 on the edition set to English and on a download compared with one changed byte.

## Checks the core took over

The checks below ran here until the takeover and now run in the teiCrafter repository, most of them on its copy of this edition.

| Former check here | Now in the core |
| --- | --- |
| `test/unit/state.test.mjs` | `test/unit/state.test.mjs` |
| `test/unit/files.test.mjs` | `test/unit/files.test.mjs`, `test/unit/save.test.mjs` |
| `test/unit/text.test.mjs` | `test/unit/text.test.mjs` |
| `test/unit/actions.test.mjs` | `test/unit/actions.test.mjs` |
| `test/unit/textview.test.mjs` | `test/unit/textview.test.mjs` |
| `test/unit/proposals.test.mjs` | `test/unit/proposals.test.mjs` |
| `test/unit/register.test.mjs`, ranking on the real person index | `test/unit/register.test.mjs` |
| `test/unit/tei-references.test.mjs` | `test/unit/tei-references.test.mjs` |
| Node assertions of the browser check, line comparison and conflict markers | `test/unit/text.test.mjs`, `test/unit/diff-and-index.test.mjs` |
| Browser check, download path and person annotation | `test/browser/start-and-download.test.mjs` |
| Browser check, in-place saving, CRLF file, editor code | `test/browser/in-place-save.test.mjs` |
| Browser check, HTR markers and conflict markers | `test/browser/markers-and-conflicts.test.mjs` |
| Browser check, working state, acceptance, existing `revisionDesc` | `test/browser/state-and-acceptance.test.mjs` |
| Browser check, data safety run | `test/browser/data-safety.test.mjs` |
| Browser check, text view, places, organisation, dates | `test/browser/text-view.test.mjs` |
| Browser check, review of proposals and action registry | `test/browser/review-and-registry.test.mjs` |
| Browser check, documents dialog and every document of the working set | `test/browser/documents.test.mjs` |
| Browser check, toolbar rows and narrow layout | `test/browser/toolbar.test.mjs`, `test/browser/header-and-reading.test.mjs` |
| `test/size-check.mjs` | `test/size-check.mjs` |

The index freshness check of the browser check stays here, in `test/unit/edition.test.mjs`.

## Gaps

- `tools/proposals-from-copy.mjs`, `tools/check-annotated-copy.mjs` and `tools/import-working-set.mjs` have no automated test. They were run by hand when they were written and adapted to the new paths at the takeover.
- The live services are not asserted. GAMS and lobid-gnd answer from fixed answers, so a change of their formats shows only in use.
- The browser cases run at desktop width. The narrow window and the phone are covered by the core and were looked at by hand at the takeover.
- `tools/trial-run/` is run by hand.

## Local references

The core checks selected references inside the open document (`docs/core/js/tei.js`, tested in its `test/unit/tei-references.test.mjs`). A present `pb/@facs` must name one unique local surface, responsibility tokens must resolve to unique local declarations in `titleStmt/respStmt`, and empty `@ref` values produce warnings. Errors count against a new acceptance and never block saving. The check does not decide whether a nonempty `@ref` names an entry of the SZD registers, which `test/unit/edition.test.mjs` checks for `#SZDPER` references in the documents of this repository, and it resolves no cross-file fragments.

### Acceptance

- Does the annotation write what an editor expects? Method: operator annotates persons in the example letter and reads the TEI. Level: professional.
- Does saving fit the Git workflow? Method: operator opens `docs/data/o_szd.1222.tei.xml` from the clone, annotates, saves and runs `git diff`. Level: contextual.
- Does editing feel fluent? Method: operator works in the editor for a while. Level: professional.

The acceptance tasks on the new state, in plain words, are listed in [plan](plan.md#acceptance-by-the-operator).

## Offline TEI return

Requirements: Python with `lxml` and a local catalogue checkout at `../SZD-split` or `SZD_SPLIT_ROOT`. The [return builder](../tools/build_return_candidate.py) rejects duplicate IDs and requires a local surface for each text page break. It checks role and change pointers, revision authors and selected local `@corresp` and `@source` targets. Preservation compares canonical XML for text and facsimile, not whole-file bytes or the correctness of the image assignment.

Run `python -m unittest discover -s test -p test_return_candidate.py` from the repository root, or `npm run return` in `test/`. The return tests exercise the catalogue and editor authority split, schema validation against the TEI All schema of the core, preserved facsimile and reading text, and changed and repeated inputs. Revision history can travel with an unapproved working copy. Local `@change`, `@who`, `@facs` and related pointers are checked. Linked JSON evidence is bound to the result. An incoming document approval or an ambiguous catalogue identifier blocks the affected return.

Run real cases with `python tools/build_return_candidate.py --manifest PATH --report PATH`. The `cases` entries give `object_id`, `catalogue`, `editor` and `out`. Relative paths start at the manifest directory. A repeated run returns the same candidate for the same inputs. The report distinguishes staged, reused and blocked items. It is written even when a blocked item produces a nonzero exit.

Add `--stage-evidence` to the single or manifest command to copy cited sibling files into the local staging directory. Matching files are reused. A conflicting file or a path reserved for a manifest, report, input or candidate blocks the case. The candidate is staged only after all cited sibling evidence is available. The report records the evidence hashes.

GAMS ingest and validation against an edition-specific ODD are separate from this return.
