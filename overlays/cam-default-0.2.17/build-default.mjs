import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { constants } from "node:fs";
import { access, copyFile, mkdir, mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const [baseArchive, outputArchive] = process.argv.slice(2).map(path => resolve(path));
if (!baseArchive || !outputArchive) {
  throw new Error("用法：node build-default.mjs <cam-default-0.2.14.zip> <cam-default-0.2.17.zip>");
}
const root = fileURLToPath(new URL("./default-pack-delta/", import.meta.url));
const parse = bytes => JSON.parse(bytes.toString("utf8"));
const hash = bytes => createHash("sha256").update(bytes).digest("hex");
const delta = parse(await readFile(join(root, "manifest-delta.json")));
if (hash(await readFile(baseArchive)) !== delta.base.archiveSha256) {
  throw new Error(`基线 ZIP 摘要不符，预期 ${delta.base.id} ${delta.base.version}`);
}
if (await access(outputArchive).then(() => true, () => false)) {
  throw new Error("输出 ZIP 已存在");
}
const manifest = parse(execFileSync("tar", ["-xOf", baseArchive, "manifest.json"]));
if (manifest.id !== delta.base.id || manifest.version !== delta.base.version) {
  throw new Error("基线清单身份不符");
}
const merge = (old, updates, key) => {
  const records = new Map(old.map(row => [row[key], row]));
  for (const row of updates) records.set(row[key], row);
  return [...records.values()];
};
manifest.version = delta.target.version;
manifest.compatibility = delta.target.compatibility;
manifest.resources = merge(manifest.resources, delta.resources, "code");
manifest.files = merge(manifest.files, delta.files, "path");
const manifestText = `${JSON.stringify(manifest, null, 2)}\n`;
if (hash(manifestText) !== delta.target.manifestSha256) {
  throw new Error("目标清单与已验收的 0.2.17 清单不同");
}
await mkdir(dirname(outputArchive), { recursive: true });
const job = await mkdtemp(join(dirname(outputArchive), ".cam-default-build-"));
try {
  const stage = join(job, "pack");
  const zip = join(job, "candidate.zip");
  await mkdir(stage);
  execFileSync("tar", ["-xf", baseArchive, "-C", stage]);
  for (const { path } of delta.files) {
    const target = join(stage, path);
    await mkdir(dirname(target), { recursive: true });
    await copyFile(join(root, path), target);
  }
  for (const file of manifest.files) {
    const bytes = await readFile(join(stage, file.path));
    if (bytes.length !== file.byteSize || hash(bytes) !== file.sha256) {
      throw new Error(`资源摘要不符：${file.path}`);
    }
  }
  await writeFile(join(stage, "manifest.json"), manifestText);
  execFileSync("tar", ["-acf", zip, "-C", stage, "assets", "definitions", "licenses", "manifest.json"]);
  await copyFile(zip, outputArchive, constants.COPYFILE_EXCL);
  console.log(`${manifest.id} ${manifest.version} · ${delta.target.manifestSha256}`);
} finally {
  await rm(job, { recursive: true, force: true });
}
