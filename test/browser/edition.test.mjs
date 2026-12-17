// One short case per slot of the SZD edition, in Chromium on the editor as
// docs/ serves it: the facsimile from GAMS, the person index, a place from the
// GND with its GeoNames link, the date of the letter, the German interface,
// an unedited save, and the document list.
// GAMS and lobid-gnd are answered by the stand-ins of ../services.mjs, and a
// case fails on any other request outside the test server and on a console
// error. What the core does with these slots is checked in teiCrafter.

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { after, afterEach, before, test } from "node:test";
import { chromium } from "playwright";
import { DOCS, DOCUMENTS, installServices, serve } from "../services.mjs";

const LETTER_BYTES = readFileSync(join(DOCS, "data", "o_szd.1222.tei.xml"));
const LETTER = LETTER_BYTES.toString("utf8");
/** The address the letter had before the takeover, which links and the guides still use. */
const OLD_ADDRESS = "/?doc=data/o_szd.1222.tei.xml";

/** @type {Awaited<ReturnType<typeof serve>>} */
let server;
/** @type {import("playwright").Browser} */
let browser;
/** @type {{ context: import("playwright").BrowserContext, outside: string[], errors: string[] }[]} */
const opened = [];

before(async () => {
  server = await serve();
  browser = await chromium.launch();
});
after(async () => {
  await browser?.close();
  await server?.close();
});
afterEach(async () => {
  for (const { context, outside, errors } of opened.splice(0)) {
    await context.close();
    assert.deepEqual(outside, [], "requests outside the test server");
    assert.deepEqual(errors, [], "console errors");
  }
});

/**
 * Opens the editor at `path` without File System Access, so saving downloads,
 * and with the editor code declined for the session, so the first save does not ask.
 * @param {string} path
 */
async function open(path) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 }, acceptDownloads: true });
  const { outside, asked } = await installServices(context, server.origin);
  await context.addInitScript(() => {
    sessionStorage.setItem("teicrafter-szd:pseudonym-declined", "1");
    delete (/** @type {any} */ (window).showOpenFilePicker);
    delete (/** @type {any} */ (window).showSaveFilePicker);
  });
  const page = await context.newPage();
  /** @type {string[]} */
  const errors = [];
  page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  page.on("pageerror", (e) => errors.push(String(e)));
  opened.push({ context, outside, errors });
  await page.goto(server.origin + path);
  await page.waitForFunction(() => "started" in document.documentElement.dataset, null, { timeout: 15000 });
  return { page, asked };
}

/** Waits until the facsimile shows the first page of a document with `pages` pages. @param {import("playwright").Page} page @param {number} pages */
const facsimileShown = (page, pages) => page.waitForFunction((n) => document.getElementById("page-label")?.textContent?.trim().startsWith(`Seite 1 von ${n}`), pages, { timeout: 15000 });

/** The text saving would write, read from the editor. @param {import("playwright").Page} page */
const editorText = (page) =>
  page.evaluate(async () => {
    const { EditorView } = await import("./core/vendor/codemirror/codemirror.js");
    return EditorView.findFromDOM(/** @type {HTMLElement} */ (document.querySelector(".cm-editor"))).state.sliceDoc();
  });

/** Selects a passage by its text and focuses the editor, as a pointer selection would. @param {import("playwright").Page} page @param {string} needle @param {number} [offset] @param {number} [length] */
const select = (page, needle, offset = 0, length = needle.length) =>
  page.evaluate(
    async ([n, o, l]) => {
      const { EditorView } = await import("./core/vendor/codemirror/codemirror.js");
      const view = EditorView.findFromDOM(/** @type {HTMLElement} */ (document.querySelector(".cm-editor")));
      const at = view.state.doc.toString().indexOf(/** @type {string} */ (n)) + /** @type {number} */ (o);
      view.dispatch({ selection: { anchor: at, head: at + /** @type {number} */ (l) }, scrollIntoView: true });
      view.focus();
    },
    /** @type {[string, number, number]} */ ([needle, offset, length]),
  );

/** Applies the open annotation dialog and waits until it has closed. @param {import("playwright").Page} page */
async function apply(page) {
  await page.click("#mark-apply");
  await page.waitForSelector("#mark-dialog", { state: "hidden" });
}

const text = (/** @type {import("playwright").Page} */ page, /** @type {string} */ sel) => page.locator(sel).innerText().then((s) => s.trim());

test("the letter opens at its old address in the German interface, with its facsimile from GAMS through the manifest the edition derives", async () => {
  const { page, asked } = await open(OLD_ADDRESS);
  await facsimileShown(page, 2);
  // The core speaks English unless the edition sets its language.
  assert.equal(await page.evaluate(() => document.documentElement.lang), "de");
  assert.match(await page.getAttribute("#tei-save", "data-tip") ?? "", /^Speichern\n/);
  assert.equal(await editorText(page), LETTER.replace(/\r\n/g, "\n"));
  assert.match(await text(page, "#doc-meta"), /^o_szd\.1222\.tei\.xml/);
  assert.deepEqual(asked.slice(0, 2), ["https://gams.uni-graz.at/o:szd.1222/sdef:IIIF/getManifest", "https://gams.uni-graz.at/stand-in/o_szd.1222/1.png"]);
});

test("a person is linked to the person index of Stefan Zweig Digital, a place to the GND with GeoNames, a date gets its ISO value, and the download holds exactly these", async () => {
  const { page, asked } = await open(OLD_ADDRESS);
  await facsimileShown(page, 2);

  await select(page, "Herr Reichner", 5, "Reichner".length);
  await page.keyboard.press("Control+.");
  await page.keyboard.press("p");
  await page.waitForSelector("#mark-ref-registers .result", { timeout: 10000 });
  assert.equal(await page.inputValue("#mark-ref-query"), "Reichner");
  const hit = page.locator("#mark-ref-registers .result", { hasText: "SZDPER.2188" });
  assert.match(await hit.innerText(), /116402873/);
  await hit.click();
  assert.equal(await text(page, "#mark-preview"), '<persName ref="#SZDPER.2188">Reichner</persName>');
  await apply(page);

  await select(page, "Berlin N.W.21", 0, "Berlin".length);
  await page.keyboard.press("Control+.");
  await page.keyboard.press("o");
  await page.click("#mark-ref-search");
  await page.waitForSelector("#mark-ref-authority .result", { timeout: 10000 });
  await page.locator("#mark-ref-authority .result", { hasText: "4005728-8" }).click();
  assert.equal(await text(page, "#mark-preview"), '<placeName ref="http://d-nb.info/gnd/4005728-8 http://www.geonames.org/2950159">Berlin</placeName>');
  await apply(page);
  assert.ok(asked.some((a) => a.startsWith("https://lobid.org/gnd/search?") && a.includes("PlaceOrGeographicName")));

  await select(page, "den 4.Januar 1935.", 0, "den 4.Januar 1935.".length);
  await page.keyboard.press("Control+.");
  await page.keyboard.press("d");
  await page.waitForSelector("#mark-when");
  assert.equal(await page.inputValue("#mark-when"), "1935-01-04");
  assert.equal(await text(page, "#mark-preview"), '<date when="1935-01-04">4.Januar 1935</date>');
  await apply(page);

  const expected = LETTER.replace("Herr Reichner", 'Herr <persName ref="#SZDPER.2188">Reichner</persName>')
    .replace("Berlin N.W.21", '<placeName ref="http://d-nb.info/gnd/4005728-8 http://www.geonames.org/2950159">Berlin</placeName> N.W.21')
    .replace("den 4.Januar 1935.", 'den <date when="1935-01-04">4.Januar 1935</date>.');
  assert.equal(await editorText(page), expected);
  const [download] = await Promise.all([page.waitForEvent("download"), page.keyboard.press("Control+s")]);
  assert.equal(download.suggestedFilename(), "o_szd.1222.tei.xml");
  assert.equal(readFileSync(/** @type {string} */ (await download.path()), "utf8"), expected);
});

test("saving the unedited letter hands over a download with the bytes of the file", async () => {
  const { page } = await open(OLD_ADDRESS);
  await facsimileShown(page, 2);
  const [download] = await Promise.all([page.waitForEvent("download"), page.keyboard.press("Control+s")]);
  assert.equal(download.suggestedFilename(), "o_szd.1222.tei.xml");
  assert.ok(readFileSync(/** @type {string} */ (await download.path())).equals(LETTER_BYTES), "the download differs from the file");
  await page.waitForFunction(() => /als Download übergeben/i.test(document.getElementById("xml-status")?.textContent ?? ""), null, { timeout: 5000 });
});

test("the document list offers every document by collection and opens another one with its facsimile", async () => {
  const { page, asked } = await open("/");
  await page.click("#docs-button");
  await page.waitForSelector(".doc-item");
  assert.equal(await page.locator(".doc-item").count(), DOCUMENTS.length);
  for (const heading of ["Korrespondenzen", "Lebensdokumente", "Werke", "Aufsatzablage"]) assert.equal(await page.locator("#docs-list h3", { hasText: heading }).count(), 1, heading);
  const other = /** @type {any} */ (DOCUMENTS.find((d) => d.objectId === "o_szd.1750"));
  await page.fill("#docs-query", other.objectId);
  assert.equal(await page.locator(".doc-item").count(), 1);
  await page.locator(`.doc-item[data-object="${other.objectId}"]`).click();
  await facsimileShown(page, other.pages);
  assert.equal(await editorText(page), readFileSync(join(DOCS, other.path), "utf8").replace(/\r\n/g, "\n"));
  assert.ok(asked.includes("https://gams.uni-graz.at/o:szd.1750/sdef:IIIF/getManifest"));
});
