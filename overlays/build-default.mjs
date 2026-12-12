import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { constants } from "node:fs";
import { access, copyFile, mkdir, mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const parse = bytes => JSON.parse(bytes.toString("utf8"));
const hash = bytes => createHash("sha256").update(bytes).digest("hex");
const merge = (old, updates, key) => {
  const records = new Map(old.map(row => [row[key], row]));
  for (const row of updates) records.set(row[key], row);
  return [...records.values()];
};
export async function buildDefault(versions) {
  const [baseArchive, outputArchive] = process.argv.slice(2).map(path => resolve(path));
  if (!baseArchive || !outputArchive) {
    throw new Error(`用法：node build-default.mjs <cam-default-0.2.14.zip> <cam-default-${versions.at(-1)}.zip>`);
  }
  if (await access(outputArchive).then(() => true, () => false)) throw new Error("输出 ZIP 已存在");
  const updates = new Map();
  let manifest, manifestText;
  for (const version of versions) {
    const root = fileURLToPath(new URL(`./cam-default-${version}/default-pack-delta/`, import.meta.url));
    const delta = parse(await readFile(join(root, "manifest-delta.json")));
    if (!manifest) {
      if (hash(await readFile(baseArchive)) !== delta.base.archiveSha256) {
        throw new Error(`基线 ZIP 摘要不符，预期 ${delta.base.id} ${delta.base.version}`);
      }
      manifest = parse(execFileSync("tar", ["-xOf", baseArchive, "manifest.json"]));
    } else if (hash(manifestText) !== delta.base.manifestSha256) {
      throw new Error(`增量基线清单摘要不符 ${version}`);
    }
    if (manifest.id !== delta.base.id || manifest.version !== delta.base.version || version !== delta.target.version) {
      throw new Error("基线或目标清单身份不符");
    }
    manifest.version = version;
    manifest.compatibility = delta.target.compatibility;
    manifest.resources = merge(manifest.resources, delta.resources, "code");
    manifest.files = merge(manifest.files, delta.files, "path");
    manifestText = `${JSON.stringify(manifest, null, 2)}\n`;
    if (hash(manifestText) !== delta.target.manifestSha256) throw new Error(`目标清单摘要不符 ${version}`);
    for (const { path } of delta.files) updates.set(path, join(root, path));
  }
  await mkdir(dirname(outputArchive), { recursive: true });
  const job = await mkdtemp(join(dirname(outputArchive), ".cam-default-build-"));
  try {
    const stage = join(job, "pack");
    const zip = join(job, "candidate.zip");
    await mkdir(stage);
    execFileSync("tar", ["-xf", baseArchive, "-C", stage]);
    for (const [path, source] of updates) {
      if (!/^(assets|definitions|licenses)\/[a-zA-Z0-9_/.-]+$/.test(path) || path.includes("..")) throw new Error("增量路径无效");
      const target = join(stage, path);
      await mkdir(dirname(target), { recursive: true });
      await copyFile(source, target);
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
    console.log(`${manifest.id} ${manifest.version} · ${hash(manifestText)}`);
  } finally {
    await rm(job, { recursive: true, force: true });
  }
}
