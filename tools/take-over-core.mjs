// Takes over the teiCrafter core from a clone of the teiCrafter repository, as
// one repeatable step: docs/core/ is replaced as a whole, docs/editor.html of
// the clone becomes docs/index.html, and the two tools of the core that this
// repository runs on its own folders (core-manifest.mjs, build-document-index.mjs)
// are copied into tools/ unchanged. Nothing of the edition (docs/edition/,
// docs/data/) is touched.
//
//   node tools/take-over-core.mjs PATH/TO/teiCrafter
//
// It stops before changing anything when the core of the clone fails its own
// hash list, or when docs/core/ here differs from its hash list, since a file
// changed here is a correction that belongs to teiCrafter first. Afterwards it
// checks the copy against its list and records version and commit in
// tools/core-source.json. Then rebuild the document index and run the checks
// (README, section Checks).

import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, rmdirSync, unlinkSync, writeFileSync } from "node:fs";
import { dirname, join, relative, resolve, sep } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const CORE = join(REPO, "docs", "core");
/** Tools of the core that address docs/core/ and docs/edition/ relative to tools/, as in this repository. */
const CORE_TOOLS = ["core-manifest.mjs", "build-document-index.mjs"];

/** Every file below `dir`, relative, with forward slashes. @param {string} dir @returns {string[]} */
const filesOf = (dir) => {
  /** @param {string} at @returns {string[]} */
  const walk = (at) => readdirSync(at, { withFileTypes: true }).flatMap((d) => (d.isDirectory() ? walk(join(at, d.name)) : [join(at, d.name)]));
  return walk(dir).map((f) => relative(dir, f).split(sep).join("/")).sort();
};

/** Every folder below `dir`, deepest first. @param {string} dir @returns {string[]} */
const foldersOf = (dir) => {
  /** @param {string} at @returns {string[]} */
  const walk = (at) => readdirSync(at, { withFileTypes: true }).filter((d) => d.isDirectory()).flatMap((d) => [...walk(join(at, d.name)), join(at, d.name)]);
  return walk(dir);
};

const fail = (/** @type {string} */ message) => {
  console.error(message);
  process.exit(1);
};

const source = process.argv[2];
if (!source) fail("Usage: node tools/take-over-core.mjs PATH/TO/teiCrafter");
const SRC = resolve(source);
const SRC_CORE = join(SRC, "docs", "core");
if (!existsSync(join(SRC_CORE, "MANIFEST.sha256"))) fail(`${SRC_CORE} holds no MANIFEST.sha256; give the root of a teiCrafter clone`);

// The check of the clone's own tool, so the copy is judged by the version it claims.
const { manifestProblems } = await import(pathToFileURL(join(SRC, "tools", "core-manifest.mjs")).href);
const theirs = manifestProblems(SRC_CORE);
if (theirs.length) fail(`The core of the clone fails its hash list, nothing was copied:\n${theirs.join("\n")}`);
if (existsSync(CORE)) {
  const ours = manifestProblems(CORE);
  if (ours.length) fail(`docs/core differs from its hash list, nothing was copied. Report the change to teiCrafter first:\n${ours.join("\n")}`);
  // File by file, then the emptied folders: the old copy is fully described by its list.
  for (const f of filesOf(CORE)) unlinkSync(join(CORE, f));
  for (const d of foldersOf(CORE)) rmdirSync(d);
}

for (const f of filesOf(SRC_CORE)) {
  mkdirSync(dirname(join(CORE, f)), { recursive: true });
  copyFileSync(join(SRC_CORE, f), join(CORE, f));
}
copyFileSync(join(SRC, "docs", "editor.html"), join(REPO, "docs", "index.html"));
for (const t of CORE_TOOLS) copyFileSync(join(SRC, "tools", t), join(REPO, "tools", t));

const problems = manifestProblems(CORE);
if (problems.length) fail(`The copy fails its hash list:\n${problems.join("\n")}`);

const { version } = JSON.parse(readFileSync(join(CORE, "VERSION.json"), "utf8"));
let commit = "";
try {
  commit = execFileSync("git", ["-C", SRC, "rev-parse", "HEAD"], { encoding: "utf8" }).trim();
  if (execFileSync("git", ["-C", SRC, "status", "--porcelain", "--", "docs/core", "docs/editor.html", ...CORE_TOOLS.map((t) => `tools/${t}`)], { encoding: "utf8" }).trim()) commit += " with uncommitted changes";
} catch {
  commit = "unknown, the source is no Git clone";
}
writeFileSync(join(REPO, "tools", "core-source.json"), `${JSON.stringify({ version, commit, files: filesOf(CORE).length }, null, 2)}\n`);
console.log(`docs/core is teiCrafter core ${version} from ${commit}, ${filesOf(CORE).length} files, hash list passes.`);
console.log("Next: node tools/build-document-index.mjs docs --list tools/working-set.json, then the checks of the README.");
