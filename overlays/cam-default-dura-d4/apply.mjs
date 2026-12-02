import { createHash, randomUUID } from "node:crypto";
import { access, mkdir, readFile, rename, rm, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = process.argv[2];
if (!root || process.argv.length !== 3) {
  throw new Error("Usage: node apply.mjs <Procet Sources working tree>");
}

const here = dirname(fileURLToPath(import.meta.url));
const pack = resolve(root, "packs", "cam-default");
const manifestPath = resolve(pack, "manifest.json");
const original = await readFile(manifestPath, "utf8");
const manifest = JSON.parse(original);
const delta = JSON.parse(await readFile(resolve(here, "manifest-delta.json"), "utf8"));
if (manifest.id !== delta.id || manifest.schemaVersion !== 1
  || !Array.isArray(manifest.resources) || !Array.isArray(manifest.files)) {
  throw new Error("Expected the schema v1 cam-default manifest");
}
if (!manifest.resources.some(row => row.code === "TCAT-H-BT40-COLLET-D1-10-A80" && row.kind === "holder")) {
  throw new Error("The reference BT40 holder is required in the default pack");
}
await access(resolve(pack, "licenses", "source-notes.md"));

const additions = [];
for (const row of delta.resources) {
  const matches = manifest.resources.filter(value => value.code === row.code || value.definition === row.definition);
  if (matches.length === 0) additions.push(row);
  else if (matches.length !== 1 || !Object.entries(row).every(([key, value]) => matches[0][key] === value)) {
    throw new Error(`Conflicting resource ${row.code}`);
  }
}

const newRecords = [];
const missingFiles = [];
const sha256 = data => createHash("sha256").update(data).digest("hex");
for (const row of delta.files) {
  const contents = await readFile(resolve(here, "payload", row.path));
  if (contents.length !== row.byteSize || sha256(contents) !== row.sha256) throw new Error(`Invalid overlay file ${row.path}`);
  const matches = manifest.files.filter(value => value.path === row.path);
  if (matches.length === 0) newRecords.push(row);
  else if (matches.length !== 1 || !Object.entries(row).every(([key, value]) => matches[0][key] === value)) {
    throw new Error(`Conflicting manifest file ${row.path}`);
  }
  const destination = resolve(pack, row.path);
  try {
    if (!(await readFile(destination)).equals(contents)) throw new Error(`Conflicting payload ${row.path}`);
  } catch (error) {
    if (error?.code !== "ENOENT") throw error;
    missingFiles.push({ destination, contents });
  }
}

for (const { destination, contents } of missingFiles) {
  await mkdir(dirname(destination), { recursive: true });
  await writeFile(destination, contents, { flag: "wx" });
}
if (additions.length || newRecords.length) {
  if (await readFile(manifestPath, "utf8") !== original) throw new Error("The default pack manifest changed while applying the overlay");
  manifest.resources.push(...additions);
  manifest.files.push(...newRecords);
  const temporary = resolve(pack, `.manifest-dura-d4-${randomUUID()}.tmp`);
  try {
    await writeFile(temporary, JSON.stringify(manifest, null, 2) + "\n", { flag: "wx" });
    await rename(temporary, manifestPath);
  } finally {
    await rm(temporary, { force: true });
  }
}
console.log(`cam-default: ${additions.length} resources and ${missingFiles.length} payloads added`);
