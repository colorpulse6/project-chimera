/** Copy and optimise approved map selections. Never modifies source art.
 * Run: node tools/prep-world-map.mjs --evidence-dir '/Volumes/Agent Workspace/Chimera/evidence/site/world-map-v3-20261217'
 */
import { readFile, writeFile, mkdir, stat, readdir } from "node:fs/promises";
import { resolve, dirname, join, basename } from "node:path";
import { fileURLToPath } from "node:url";
import { createHash } from "node:crypto";
import { parseArgs } from "node:util";
import sharp from "sharp";
const site = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const { values } = parseArgs({
  options: {
    "evidence-dir": { type: "string" },
    regions: { type: "string" },
  },
});
const selected = new Set((values.regions ?? "").split(",").filter(Boolean));
if (
  !values["evidence-dir"]?.startsWith(
    "/Volumes/Agent Workspace/Chimera/evidence/",
  )
)
  throw Error("Supply an external-drive evidence directory.");
const evidence = values["evidence-dir"];
// Refuse to create evidence on the internal disk when the external volume is absent.
const volume = await stat("/Volumes/Agent Workspace");
if (volume.dev === (await stat("/Volumes")).dev)
  throw Error("Agent Workspace must be a mounted external volume");
await mkdir(evidence, { recursive: true });
const roots = {
  project: resolve(site, ".."),
  site,
  drive: resolve(
    process.env.HOME,
    "Desktop/projects/Freelance/.coop-shots/world-map-design/drive-art",
  ),
  evidence: "/Volumes/Agent Workspace/Chimera/evidence/round6",
};
const manifest = JSON.parse(
  await readFile(join(site, "tools/world-map-assets.json"), "utf8"),
);
const output = join(site, "public/media/world-map");
await mkdir(join(output, "art"), { recursive: true });
const digest = (bytes) => createHash("sha256").update(bytes).digest("hex");
let world = JSON.parse(await readFile(join(site, "src/data/world-map/world.json"), "utf8"));
// A region-only refresh never rewrites the base painting or unrelated records.
if (!selected.size) {
  const master = await readFile(
    join(roots[manifest.baseMap.root], manifest.baseMap.source),
  );
  const meta = await sharp(master).metadata();
  if (meta.width !== 4096 || meta.height !== 3072)
    throw Error("Unexpected base map dimensions");
  await sharp(master)
    .resize({ width: 1200 })
    .webp({ quality: 79 })
    .toFile(join(output, "world-v3-preview.webp"));
  await sharp(master)
    .webp({ quality: 91 })
    .toFile(join(output, "world-v3-full.webp"));
  world = {
    baseMap: {
      preview: "/media/world-map/world-v3-preview.webp",
      src: "/media/world-map/world-v3-full.webp",
      size: [4096, 3072],
      grid: [1600, 1200],
      layout: "A",
      approved: true,
      approvedBy: "Nic, 17 Dec 2026, 19:27 CET",
      sha256: digest(master),
    },
    visibility: manifest.visibility,
    regions: [],
    approvalScope: manifest.approval,
  };
  // Preserve the approved list order, independently of filename/glob ordering.
  world.regions = [
    "havenwood",
    "lumina",
    "spillway",
    "cove",
    "long-road",
    "high-pass",
    "desert",
    "salt-road",
    "kesler-pi",
    "zephyr",
    "aethelburg",
    "osnis",
    "white-lamps",
    "hanging-sea",
    "archive",
    "shadow",
    "colossus",
    "hush",
    "rustwater",
    "neo-veridia",
    "sylvandell",
    "whisperwind",
    "krystallos",
    "shifting-wastes",
  ];
}
const dataDir = join(site, "src/data/world-map");
const records = new Map();
for (const file of await readdir(join(dataDir, "regions"))) {
  if (!file.endsWith(".json")) continue;
  const r = JSON.parse(await readFile(join(dataDir, "regions", file), "utf8"));
  if (selected.size && !selected.has(r.id)) continue;
  r.art = [];
  records.set(r.id, r);
}
for (const id of selected) if (!records.has(id)) throw Error("Unknown selected region: " + id);
const copies = new Map();
const audit = [];
for (const art of manifest.art) {
  if (selected.size && !selected.has(art.region)) continue;
  if (!records.has(art.region)) throw Error("Unknown region: " + art.region);
  const source = join(roots[art.root], art.source);
  const bytes = await readFile(source);
  const hash = digest(bytes);
  let result = copies.get(hash);
  if (!result) {
    const metadata = await sharp(bytes).metadata();
    const name =
      basename(art.source)
        .replace(/\.[^.]+$/, "")
        .replace(/[^a-zA-Z0-9-]/g, "-")
        .slice(0, 55) +
      "-" +
      hash.slice(0, 10);
    const light = join(output, "art", name + ".webp");
    const thumb = join(output, "art", name + "-thumb.webp");
    await sharp(bytes)
      .rotate()
      .resize({ width: 2048, withoutEnlargement: true })
      .webp({ quality: 86 })
      .toFile(light);
    await sharp(bytes)
      .rotate()
      .resize({ width: 720, withoutEnlargement: true })
      .webp({ quality: 77 })
      .toFile(thumb);
    const m = await sharp(light).metadata();
    result = {
      src: "/media/world-map/art/" + name + ".webp",
      thumbnail: "/media/world-map/art/" + name + "-thumb.webp",
      width: m.width,
      height: m.height,
      sourceWidth: metadata.width,
      sourceHeight: metadata.height,
      sha256: hash,
    };
    copies.set(hash, result);
  }
  const record = records.get(art.region);
  record.art.push({
    ...result,
    kind: art.kind,
    caption: art.caption,
    approved: art.approved,
  });
  audit.push({ ...art, ...result });
}
for (const record of records.values()) {
  await writeFile(
    join(dataDir, "regions", record.id + ".json"),
    JSON.stringify(record, null, 2) + "\n",
  );
}
if (!selected.size) await writeFile(
  join(dataDir, "world.json"),
  JSON.stringify(world, null, 2) + "\n",
);
await writeFile(
  join(evidence, "asset-audit.json"),
  JSON.stringify(
    {
      master: manifest.baseMap,
      masterSha256: world.baseMap.sha256,
      art: audit,
    },
    null,
    2,
  ) + "\n",
);
console.log(
  `Prepared ${copies.size} unique images (${audit.length} region selections), two sizes each.${selected.size ? " Base map left unchanged." : " Plus the 4096px map and 1200px preview."}`,
);
