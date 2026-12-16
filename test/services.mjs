// What the browser cases of this repository share: a static server of this
// machine over docs/, as GitHub Pages serves it, and local stand-ins for the
// two outside services the edition talks to, the IIIF manifests and images
// of GAMS and the GND search of lobid-gnd. Every other request outside the
// test server is aborted and recorded, so a case that needs the network fails.

import { readFile } from "node:fs/promises";
import { createServer } from "node:http";
import { extname, join, normalize, sep } from "node:path";
import { fileURLToPath } from "node:url";

export const DOCS = fileURLToPath(new URL("../docs/", import.meta.url));
const INDEX = JSON.parse(await readFile(join(DOCS, "data", "index.json"), "utf8"));
export const DOCUMENTS = INDEX.collections.flatMap((/** @type {any} */ c) => c.documents);
/** The one page image the stand-in serves for every page: an image file of the core, so no facsimile is delivered. */
const PAGE_IMAGE = await readFile(join(DOCS, "core", "vendor", "openseadragon", "images", "home_rest.png"));

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json",
  ".xml": "application/xml",
  ".rng": "application/xml",
  ".wasm": "application/wasm",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".woff2": "font/woff2",
};

/** Serves docs/ on a free port of 127.0.0.1. @returns {Promise<{ origin: string, close: () => Promise<void> }>} */
export async function serve() {
  const base = normalize(DOCS).replace(/[\\/]?$/, sep);
  const server = createServer(async (req, res) => {
    const path = decodeURIComponent(new URL(req.url ?? "/", "http://x").pathname);
    const file = normalize(join(base, path.endsWith("/") ? `${path}index.html` : path));
    try {
      if (!file.startsWith(base)) throw new Error("outside docs/");
      res.writeHead(200, { "content-type": TYPES[extname(file)] ?? "application/octet-stream", "cache-control": "no-store" }).end(await readFile(file));
    } catch {
      res.writeHead(404).end();
    }
  });
  await new Promise((done) => server.listen(0, "127.0.0.1", () => done(undefined)));
  const { port } = /** @type {import("node:net").AddressInfo} */ (server.address());
  return { origin: `http://127.0.0.1:${port}`, close: () => new Promise((done) => server.close(() => done(undefined))) };
}

const MANIFEST = /^https:\/\/gams\.uni-graz\.at\/o:(szd\.\d+)\/sdef:IIIF\/getManifest$/;
const IMAGE = /^https:\/\/gams\.uni-graz\.at\/stand-in\/(o_szd\.\d+)\/(\d+)\.png$/;
const LOBID = "https://lobid.org/gnd/search";
const CORS = { "access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "GET, OPTIONS" };

/**
 * The answer of the stand-in GND search: reduced shapes of the lobid-gnd
 * search answer with the fields docs/edition/lobid.js reads, not recorded
 * responses. Berlin carries the GeoNames link its GND record has in sameAs;
 * name, identifier and years of the publisher are those of the person index
 * (SZDPER.2188).
 * @param {URL} url
 */
export function lobidAnswer(url) {
  if (url.searchParams.get("filter")?.endsWith("PlaceOrGeographicName"))
    return {
      member: [
        { gndIdentifier: "4005728-8", preferredName: "Berlin", type: ["PlaceOrGeographicName"], geographicAreaCode: [{ label: "Deutschland" }], sameAs: [{ id: "https://sws.geonames.org/2950159" }] },
        { gndIdentifier: "1234567-1", preferredName: "Berlin-Mitte", type: ["PlaceOrGeographicName"] },
      ],
    };
  return { member: [{ gndIdentifier: "116402873", preferredName: "Reichner, Herbert", dateOfBirth: ["1899-03-04"], dateOfDeath: ["1971"] }] };
}

/**
 * The manifest stand-in, in the shape docs/core/js/iiif.js reads of a IIIF
 * Presentation 2 manifest, with one canvas per <pb> of the document labelled
 * by its @n. It is not a recorded answer of GAMS, whose page labels, image
 * sizes and tile services it does not reproduce.
 * @param {string} objectId such as o_szd.1222
 */
async function manifestFor(objectId) {
  const entry = DOCUMENTS.find((/** @type {any} */ d) => d.objectId === objectId);
  if (!entry) return null;
  const xml = await readFile(join(DOCS, entry.path), "utf8");
  const breaks = [...xml.matchAll(/<pb\b[^>]*>/g)].map((m) => /\bn="([^"]*)"/.exec(m[0])?.[1] ?? "");
  return {
    label: objectId,
    sequences: [{ canvases: breaks.map((n, i) => ({ label: n || String(i + 1), images: [{ resource: { "@id": `https://gams.uni-graz.at/stand-in/${objectId}/${i + 1}.png` } }] })) }],
  };
}

/**
 * Answers the two services on a browser context and aborts every other
 * request outside the test server.
 * @param {import("playwright").BrowserContext} context @param {string} origin
 * @returns {Promise<{ outside: string[], asked: string[] }>} outside: aborted addresses; asked: the stand-in addresses that were answered
 */
export async function installServices(context, origin) {
  /** @type {string[]} */
  const outside = [];
  /** @type {string[]} */
  const asked = [];
  await context.route("**/*", async (route) => {
    const request = route.request();
    const address = request.url();
    if (address.startsWith(`${origin}/`) || address.startsWith("data:") || address.startsWith("blob:")) return route.continue();
    if (request.method() === "OPTIONS") return route.fulfill({ status: 204, headers: CORS });
    const manifest = MANIFEST.exec(address);
    const body = manifest && (await manifestFor(`o_${manifest[1]}`));
    if (body) {
      asked.push(address);
      return route.fulfill({ headers: CORS, contentType: "application/ld+json", body: JSON.stringify(body) });
    }
    if (IMAGE.test(address)) {
      asked.push(address);
      return route.fulfill({ headers: CORS, contentType: "image/png", body: PAGE_IMAGE });
    }
    if (address.startsWith(`${LOBID}?`)) {
      asked.push(address);
      return route.fulfill({ headers: CORS, json: lobidAnswer(new URL(address)) });
    }
    outside.push(address);
    return route.abort();
  });
  return { outside, asked };
}
