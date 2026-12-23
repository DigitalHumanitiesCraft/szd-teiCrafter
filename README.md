# teiCrafter SZD

The editing tool of [Stefan Zweig Digital](https://stefanzweig.digital), with the TEI source on
the left and the facsimile in an OpenSeadragon viewer on the right. Editor and research data live
in one Git repository, so an edition team divides the documents, edits them in the browser and
exchanges the results by commit and push.

The editor is the [teiCrafter](https://github.com/DigitalHumanitiesCraft/teiCrafter) core, copied
unchanged into `docs/core/`, with the Stefan Zweig Digital edition beside it in `docs/edition/`
and the documents in `docs/data/`. The core was formed from the editor that stood in this
repository until 12 December 2026 and was made general in the teiCrafter repository. This
repository keeps what belongs to the edition, its configuration, annotation actions, registers,
documents, annotation rules, evidence and checks. The core is version 0.3.0, a research preview
that no edition team has used yet.

## What it does

- Lists the documents of the repository by collection (correspondence, life documents, works,
  essay files) in a searchable list with title, object id, shelf mark, pages, open work and
  working state. `?doc=data/o_szd.1222.tei.xml` opens the example letter directly, as it has
  since the start.
- Edits TEI in a code editor or in a text view of the same document that hides the markup, in a
  German interface. A new document starts from the template of the edition, empty or from a
  plain text file.
- Annotates at the selection by the rules in `knowledge/annotation.md`. A menu offers person,
  place, organisation, date, deletion, uncertain reading and addition, the parts of a letter
  (place and date, salutation, closing formula, signature) and any other element of the TEI
  where the schema allows it at that place. Persons and organisations
  are found in the Stefan Zweig Digital indexes or in the GND through lobid-gnd, places in the GND
  with their GeoNames link, and dates are proposed as ISO values. The HTR markers `~~…~~`, `[?]`
  and `{…}` and the other open work of the machine transcription are counted, and F8 walks
  through them. The actions are data in `docs/edition/actions.json`.
- Loads proposals of an LLM (Large Language Model) agent from a file and lets a person accept,
  change or reject each one, recording the review in the TEI.
- Checks well-formedness while typing and validates against TEI All (P5 4.11.0) until the
  project schema of Stefan Zweig Digital exists.
- Shows the working state of each document up to acceptance, which is written into
  `revisionDesc`.
- Loads the facsimile from the GAMS IIIF manifest derived from `idno[@type="objectId"]` and follows
  the caret page by page.
- Saves in place where the browser supports it (Chrome, Edge), changing only what a person
  edited, and otherwise as a download.

What the editor does in detail is described in the
[knowledge base of the core](https://github.com/DigitalHumanitiesCraft/teiCrafter/blob/main/knowledge/INDEX.md).

## Working as a team member

You need Git, Chrome or Edge, Python 3 to serve the folder, Node.js 22 or newer to rebuild the
document list, and write access to the repository.

1. Clone the repository with
   `git clone https://github.com/DigitalHumanitiesCraft/szd-teiCrafter.git` and serve its `docs/`
   folder with this command in the repository root, then open http://127.0.0.1:8000/ in Chrome or Edge.

   ```
   python -c "from functools import partial; from http.server import *; ThreadingHTTPServer.request_queue_size = 128; ThreadingHTTPServer(('127.0.0.1', 8000), partial(SimpleHTTPRequestHandler, directory='docs')).serve_forever()"
   ```

   Plain `python -m http.server` keeps only five waiting connections and refuses some of the many files the editor loads at once, so the editor often does not start.
2. To save into your clone, open the file itself with „TEI-Datei öffnen“ from
   `docs/data/<collection>/` of your clone (the example letter lies in `docs/data/` itself). For a document chosen from the collections,
   Chrome and Edge ask where to save it. Other browsers save it as a download.
3. On the first save the editor asks for your code, a short pseudonym such as `E01` that the
   project team maps to you, never your real name. Each save then records it with the date in the
   file (ADR-018 in `knowledge/specification.md`).
4. Edit and annotate. Save with Ctrl+S even when unfinished. A file write reports the working
   state. A download confirms handoff to the browser, not a completed disk write.
5. Check your changes with `git diff`, commit them with a message naming the document, and push.
   Pull before you start the next document, so that a colleague's commits arrive first. If a pull
   changed the file you have open, the editor asks before overwriting it.
6. Check accuracy against the facsimile. Once valid and free of open work, accept it with
   „Abnehmen“ in the header and save. Whenever you change a document, rebuild the document list with
   `node tools/build-document-index.mjs docs --list tools/working-set.json` and commit
   `docs/data/index.json` with it, because the list holds title, open work and state of each document.

Two people should not edit the same file at the same time. If a merge produces Git conflict
markers, the editor names them and the passage can be resolved in the XML view.

## Layout

```
docs/                 the published site, served by GitHub Pages
  index.html          start page of the core, never changed here
  core/               copy of the teiCrafter core with VERSION.json and MANIFEST.sha256, never changed here
  edition/            the Stefan Zweig Digital edition: edition.js, actions.json, register/, logo
  data/               the documents, one folder per collection, index.json, IMPORT.md, NOTICE.md
tools/                take-over-core.mjs, document index, registers, import, proposals, offline return, trial run
test/                 checks of the edition (Node, Chromium, Python), the only place with Node packages
evidence/             frozen results of agent runs and reviews with checksum manifests
knowledge/            requirements, decisions, data, annotation rules, checks and plan, from knowledge/INDEX.md
```

## Tools

- `node tools/take-over-core.mjs PATH/TO/teiCrafter` replaces `docs/core/` and `docs/index.html`
  by the core of a teiCrafter clone, after checking both copies against their hash lists, and
  records version and commit in `tools/core-source.json`. Run the checks afterwards.
- `node tools/build-document-index.mjs docs --list tools/working-set.json` rebuilds
  `docs/data/index.json`, the document list.
- `node tools/import-working-set.mjs [path to szd-htr]` imports the working set byte-exact from the
  szd-htr pipeline and records provenance in `docs/data/IMPORT.md`. It never overwrites a file
  that has been corrected here.
- `node tools/build-person-index.mjs` and `node tools/build-organisation-index.mjs` rebuild
  `docs/edition/register/szd-persons.json` and `szd-organisations.json` from the indexes at GAMS.
- `node tools/proposals-from-copy.mjs <annotated copy>` turns a working copy an agent annotated
  directly into a proposal file. `node tools/check-annotated-copy.mjs <file>` checks such a copy
  against its original in the editor.
- `python tools/build_return_candidate.py` builds the offline TEI return with the catalogue
  header of SZD-split.
- `tools/trial-run/` holds the PowerShell scripts and German guide of the local trial run.

## Checks

```
cd test && npm install && npx playwright install chromium   # once
npm run check
```

The checks need no network and no running server. Where `lxml` or a checkout of SZD-split is
missing, the checks of the offline return are skipped and say so. They cover the copy of the core, the slots of
the edition, the action registry, the registers, the documents and their index, the boundary of
the published folder, a short browser case per part of the edition and the offline return, which
needs `lxml` and a checkout of SZD-split ([testing](knowledge/testing.md)). The editor itself is
tested in the teiCrafter repository.

## Licence

Code under MIT, see `LICENSE`. The documentation, meaning this README, `knowledge/` and the guide of
the trial run, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The TEI documents are CC BY 4.0 per Stefan Zweig Digital, see
`docs/data/NOTICE.md` and `docs/data/IMPORT.md`, and the registers likewise, see
`docs/edition/register/NOTICE.md`. The core is under
MIT (`docs/core/LICENSE`), and its vendored libraries and the TEI schema keep their licences, each
stated in its `NOTICE.md`. The Digital Humanities Craft logo is
not under the MIT licence, see `docs/edition/NOTICE.md`.
