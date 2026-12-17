// The checks this repository runs on its own folders, without a browser and
// without network: the copy of the core is the version it claims, the edition
// passes the slot check of that core, the registry and the registers are the
// edition's, every document is listed, imported and well-formed, the document
// index is in step with the files, and docs/ holds only what may be public.
// The core's own behaviour is checked in the teiCrafter repository.

import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join, relative, sep } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { checkAgainstSchema, loadActions } from "../../docs/core/js/actions.js";
import { checkEdition } from "../../docs/core/js/edition-check.js";
import { schemaChecker } from "../../docs/core/js/schema.js";
import { readXml } from "../../docs/core/js/wellformed.js";
import edition from "../../docs/edition/edition.js";
import { isGndId } from "../../docs/edition/gnd.js";
import { buildIndex } from "../../tools/build-document-index.mjs";
import { manifestProblems } from "../../tools/core-manifest.mjs";

const REPO = fileURLToPath(new URL("../../", import.meta.url));
const DOCS = join(REPO, "docs");
const read = (/** @type {string} */ path) => readFileSync(join(REPO, path), "utf8");
const WORKING_SET = JSON.parse(read("tools/working-set.json"));
const LIST = join(REPO, "tools", "working-set.json");

/** Every file below a folder, relative to docs/ with forward slashes. @param {string} dir @returns {string[]} */
const filesOf = (dir) =>
  readdirSync(dir, { withFileTypes: true }).flatMap((d) => (d.isDirectory() ? filesOf(join(dir, d.name)) : [relative(DOCS, join(dir, d.name)).split(sep).join("/")]));

test("docs/core is the core version tools/core-source.json names, unchanged, and docs/index.html starts it", () => {
  assert.deepEqual(manifestProblems(join(DOCS, "core")), []);
  const { version } = JSON.parse(read("docs/core/VERSION.json"));
  assert.equal(JSON.parse(read("tools/core-source.json")).version, version);
  const page = read("docs/index.html");
  assert.match(page, /<script type="module" src="core\/js\/boot\.js"><\/script>/);
  assert.match(page, /href="core\/css\/app\.css"/);
});

test("the edition passes the slot check of the core, speaks German, and every file a slot names exists", () => {
  const schema = JSON.parse(read("docs/core/edition.schema.json"));
  assert.deepEqual(checkEdition(edition, schema), []);
  // The core speaks English when the slot is left out; the edition team works in German.
  assert.equal(edition.language, "de");
  const named = [
    edition.actions,
    edition.documents,
    edition.newDocument.template,
    ...edition.schemas.map((/** @type {{ url: string }} */ s) => s.url),
    ...Object.values(edition.registers).map((/** @type {{ file: string }} */ r) => r.file),
    ...edition.footer.flatMap((/** @type {{ image?: string }} */ f) => (f.image ? [f.image] : [])),
  ];
  for (const path of named) assert.ok(existsSync(join(DOCS, path)), `${path} is named by edition.js but missing`);
});

test("the registry holds the actions and letter parts of knowledge/annotation.md, and TEI All knows each of them", () => {
  const registry = JSON.parse(read("docs/edition/actions.json"));
  const schema = schemaChecker(read(`docs/${edition.schemas.at(-1).url}`));
  const actions = checkAgainstSchema(loadActions(registry), schema);
  assert.deepEqual(
    actions.map((a) => `${a.id} ${a.label} ${a.key} <${a.element}>${a.within ? ` in <${a.within}>` : ""} ${a.resolves?.marker ?? "-"} ${a.refused || "ok"}`),
    [
      "person Person p <persName> - ok",
      "place Ort o <placeName> - ok",
      "organisation Organisation g <orgName> - ok",
      "date Datum d <date> - ok",
      "del Streichung s <del> ~~([^~\\n<>]+?)~~ ok",
      "unclear Unsicher u <unclear> ([^\\s<>[\\]{}]+)\\[\\?\\] ok",
      "add Ergänzung e <add> \\{([^{}\\n<>]+)\\} ok",
      "dateline Ort und Datum l <dateline> in <opener> - ok",
      "salutation Anrede a <salute> in <opener> - ok",
      "greeting Gruß r <salute> in <closer> - ok",
      "signature Unterschrift i <signed> in <closer> - ok",
    ],
  );
});

test("the registers hold well-formed, unique identifiers, and every index reference of a document resolves", () => {
  const persons = JSON.parse(read("docs/edition/register/szd-persons.json"));
  const organisations = JSON.parse(read("docs/edition/register/szd-organisations.json"));
  for (const [list, form] of /** @type {[any[], RegExp][]} */ ([
    // The person index of GAMS holds one identifier with a letter suffix, SZDPER.2080a.
    [persons.persons, /^SZDPER\.\d+[a-z]?$/],
    [organisations.entries, /^SZDORG\.\d+$/],
  ])) {
    assert.ok(list.length > 0);
    assert.equal(new Set(list.map((e) => e.id)).size, list.length, "an identifier occurs twice");
    for (const e of list) {
      assert.match(e.id, form);
      assert.ok(e.name && e.search, `${e.id} has no name or search field`);
      if (e.gnd) assert.ok(isGndId(e.gnd), `${e.id} carries the GND ${e.gnd}`);
    }
  }
  const known = new Set(persons.persons.map((/** @type {{ id: string }} */ p) => p.id));
  const person = edition.registers.persons;
  for (const p of persons.persons) {
    assert.ok(person.isId(p.id), p.id);
    assert.equal(person.idOf(person.ref(p.id)), p.id);
  }
  const unresolved = [];
  for (const path of filesOf(join(DOCS, "data")).filter((f) => f.endsWith(".xml"))) {
    for (const [, id] of read(`docs/${path}`).matchAll(/\bref="#(SZDPER\.\d+[a-z]?)"/g)) if (!known.has(id)) unresolved.push(`${path} #${id}`);
  }
  assert.deepEqual(unresolved, []);
});

test("every document is listed in the working set, recorded in IMPORT.md, and well-formed with its object id", async () => {
  const listed = WORKING_SET.documents.map((/** @type {{ objectId: string, collection: string, target?: string }} */ d) => d.target ?? `data/${d.collection}/${d.objectId}.tei.xml`);
  const files = filesOf(join(DOCS, "data")).filter((f) => f.endsWith(".xml"));
  assert.deepEqual([...files].sort(), [...listed].sort());
  const record = read("docs/data/IMPORT.md");
  for (const d of WORKING_SET.documents) {
    const path = d.target ?? `data/${d.collection}/${d.objectId}.tei.xml`;
    assert.ok(record.includes(`| \`${d.objectId}\` | ${d.collection} | \`${path}\` |`), `${d.objectId} has no row in IMPORT.md`);
    const text = read(`docs/${path}`);
    const reading = await readXml(text);
    assert.ok(reading.wellFormed, `${path} is not well-formed: ${reading.messages[0]?.message}`);
    assert.match(text, new RegExp(`<idno[^>]*type="objectId"[^>]*>${d.objectId.replace(".", "\\.")}</idno>`), `${path} names another object`);
  }
});

test("docs/data/index.json is in step with the files (node tools/build-document-index.mjs docs --list tools/working-set.json)", async () => {
  assert.equal(read("docs/data/index.json"), await buildIndex(DOCS, { list: LIST }));
});

test("docs/ holds only the editor, the edition and documents whose rights are stated", () => {
  const files = filesOf(DOCS);
  // The core is described by its hash list; its own notices and READMEs stay as they are.
  const notes = files.filter((f) => f.endsWith(".md") && !f.startsWith("core/"));
  // Markdown under docs/ is provenance and rights only; .nojekyll keeps Pages from rendering it as pages.
  assert.deepEqual(notes.filter((f) => !/(^|\/)(NOTICE|IMPORT|README)\.md$/.test(f)), []);
  assert.ok(files.includes(".nojekyll"));
  for (const f of files) assert.doesNotMatch(f, /(^|\/)(knowledge|evidence|test|tools|trial-run)\/|(^|\/)(CLAUDE|AGENTS|CLAUDE\.local)\.md$|journal|handoff/i, f);
  for (const folder of ["data", "edition", "edition/register"]) assert.ok(files.includes(`${folder}/NOTICE.md`), `${folder}/ has no NOTICE.md`);
  // The only image of the edition is the logo, under the rights its NOTICE states; facsimile images are never delivered.
  assert.deepEqual(files.filter((f) => !f.startsWith("core/") && /\.(png|jpe?g|gif|webp|tiff?)$/i.test(f)), ["edition/dhcraft-logo.png"]);
  assert.match(read("docs/edition/NOTICE.md"), /dhcraft-logo\.png[\s\S]*all rights reserved/);
});
