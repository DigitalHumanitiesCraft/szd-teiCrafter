<!-- template: Action layer template v0.7, https://dhcraft.org/Promptotyping/templates/action-layer.md, with the edition block of teiCrafter template/README.md -->

# Agent instructions

This repository holds the editor of one TEI edition, built on the teiCrafter core.

- `docs/core/` is a copy of the teiCrafter core and is never changed here. A need the edition folder
  cannot express is reported to teiCrafter as an issue with a short TEI example.
- The edition is adapted only in `docs/edition/` and `docs/data/`. A slot left out of
  `docs/edition/edition.js` switches its feature off. The slots stand in `docs/core/edition.schema.json`.
- `knowledge/annotation.md` is the source of the registry in `docs/edition/`. Change both in the same
  commit, and run the check of the edition afterwards.
- People of the project decide what is marked and how. The agent proposes entries from real passages of
  the sources and looks up each element in the TEI Guidelines.
- `docs/` is served publicly when GitHub Pages is switched on. A document goes into `docs/data/` only
  when its rights permit publication, with source and rights in `docs/data/NOTICE.md`.
- Saving must change only what a person edited. A diff that shows any other change is reported to
  teiCrafter.
- A newer core replaces `docs/core/` as a whole, followed by the check of the edition.

## The Stefan Zweig Digital edition

teiCrafter SZD is the tool of the Stefan Zweig Digital edition, in which the edition team corrects and annotates the TEI of documents from the Stefan Zweig Digital collections beside their GAMS facsimile. Work follows Promptotyping. The documents in `knowledge/` hold requirements, data, annotation rules and the plan, and the operator decides on scope, editorial rules and acceptance.

### Knowledge base

Read `knowledge/INDEX.md` at every session start, then `## Open` at the top of `knowledge/journal.md`, then the documents the task needs.

| Task | Read first |
|---|---|
| Requirements, decisions, what the edition configures | `knowledge/specification.md` |
| Documents, working set, facsimile, registers | `knowledge/data.md` |
| Annotation rules | `knowledge/annotation.md` |
| Settings of the edition in the interface | `knowledge/design.md` |
| Checks | `knowledge/testing.md` |
| Next steps, taking over a newer core | `knowledge/plan.md` |
| Behaviour of the editor itself | the knowledge base of the core, https://github.com/DigitalHumanitiesCraft/teiCrafter/blob/main/knowledge/INDEX.md |

### Working rules

- Open points: verify source and target of every point used from `## Open`, integrate durable content first, then remove the point.
- Journal: one entry per coherent transition with the fields that have content. Status, open tasks and detailed results belong in their own documents.
- The registers in `docs/edition/register/` are built by the tools from the GAMS indexes and are not edited by hand. Errors in them belong to SZD-split ([data](knowledge/data.md#limits)).
- Never alter research data under `docs/data/` beyond the requested edit, and keep its bytes (`.gitattributes` marks it `-text`). An imported document is corrected here from then on (ADR-010).
- No volatile numbers in agent instructions or in `knowledge/`. Future work goes to `knowledge/plan.md`.
- Add no build step, runtime CDN or API key (ADR-001), and no behaviour of another edition.
- Push, merge into `main` and changes to the public site wait for the operator.

### Commands

- Serve: `python -c "from functools import partial; from http.server import *; ThreadingHTTPServer.request_queue_size = 128; ThreadingHTTPServer(('127.0.0.1', 8000), partial(SimpleHTTPRequestHandler, directory='docs')).serve_forever()"` in the repository root. Nothing outside `docs/` is served. Plain `python -m http.server` keeps only five waiting connections and refuses some of the many files the editor loads at once, so the editor often does not start.
- Checks: `cd test && npm run check`, without network or server. `npm run unit` and `npm run browser` alone are faster. `npm run return` needs `lxml` and SZD-split at `../SZD-split` or `SZD_SPLIT_ROOT`.
- Newer core: `node tools/take-over-core.mjs PATH/TO/teiCrafter`, then the checks ([plan](knowledge/plan.md#taking-over-a-newer-core)).
- Document index: `node tools/build-document-index.mjs docs --list tools/working-set.json` after an import and after every change of a document, because the list holds title, open work and state.
- Working set: `node tools/import-working-set.mjs [szd-htr clone]` imports `tools/working-set.json` and records provenance in `docs/data/IMPORT.md`.
- Registers: `node tools/build-person-index.mjs` and `node tools/build-organisation-index.mjs` rebuild the registers from GAMS.
- Proposals from an annotated copy: `node tools/proposals-from-copy.mjs <copy> --producer "llm-agent, model"` (ADR-016). `node tools/check-annotated-copy.mjs <file>` checks a copy against its original in the editor and needs the server on port 8000 or `BASE_URL`.
- Offline return: `python tools/build_return_candidate.py --manifest PATH --report PATH` ([testing](knowledge/testing.md#offline-tei-return)).
- Trial run: `tools/trial-run/setup.ps1` builds a local team sandbox under the ignored `trial-run/`, guide in `tools/trial-run/README.md`.

### Conventions

- Native ES modules in `docs/edition/`, escaping at every trust boundary, GND identifiers validated before they enter markup.
- Git: stage files by explicit path, English imperative commit messages.
