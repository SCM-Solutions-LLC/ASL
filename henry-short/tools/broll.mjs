// One AI B-roll clip from a still, through the Muapi REST API. Costs real money per call.
//
//   npm run broll -- <name> --model <id> --image public/<still> --prompt "<motion>" --max-usd 0.30
//   npm run broll -- --models          list the models and whether their licence is cleared
//
// It refuses rather than spends. GUARDRAILS D2: only a model whose terms docs/video-licensing.md has
// cleared may run. D1: the still it animates must already be declared shippable in
// public/SOURCES.json, and the clip it writes (public/broll/<name>.mp4) is declared there in the same
// step, marked synthetic so the kit turns on the AI labels (E3). An existing clip is never
// regenerated: delete it first if a retake is really wanted, since every call is billed.
//
// Key (F3): $MUAPI_API_KEY, or {"api_key": "..."} in ~/.config/henry-short/muapi.json. Never printed.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { basename } from "node:path";
import { pathToFileURL } from "node:url";

const API = "https://api.muapi.ai/api/v1";
const MANIFEST = "public/SOURCES.json";

// Prices per ~5 s clip from muapi.ai/pricing, read 2026-11-20; re-read before trusting them.
// `cleared` is set only from a CLEAR verdict in docs/video-licensing.md, in the same commit.
export const MODELS = {
  "wan2.1-i2v": { endpoint: "wan2.1-image-to-video", imageField: "image_url", usd: 0.3, cleared: false },
  "kling2.1-std-i2v": { endpoint: "kling-v2.1-standard-i2v", imageField: "image_url", usd: 0.225, cleared: false },
  "runway-i2v": { endpoint: "runway-image-to-video", imageField: "image_url", usd: 0.15, cleared: true },
  "veo3-fast-i2v": { endpoint: "veo3-fast-image-to-video", imageField: "images_list", usd: 0.6, cleared: true },
};

// Everything that must hold before a cent is spent. Returns a list of problems.
export function problems({ name, model, image, prompt, maxUsd }, manifest, exists = existsSync) {
  const out = [];
  if (!/^[a-z0-9-]+$/.test(name ?? "")) out.push(`clip name "${name}" must be lowercase letters, digits and dashes.`);
  const m = MODELS[model];
  if (!m) out.push(`unknown model "${model}"; one of: ${Object.keys(MODELS).join(", ")}.`);
  else if (!m.cleared) out.push(`${model} is not cleared in docs/video-licensing.md (D2).`);
  if (m && !(m.usd <= maxUsd)) out.push(`${model} costs about $${m.usd} a clip; --max-usd is ${maxUsd ?? "missing"}.`);
  if (!prompt?.trim()) out.push(`--prompt is required: describe the motion, not a new scene.`);
  const entry = manifest[image];
  if (!image?.startsWith("public/") || !exists(image)) out.push(`--image ${image} is not a file under public/.`);
  else if (!entry || entry.ship !== true) out.push(`${image} needs its own ship: true entry in ${MANIFEST} before it is uploaded (D1).`);
  if (exists(`public/broll/${name}.mp4`)) out.push(`public/broll/${name}.mp4 exists; delete it first to pay for a retake.`);
  return out;
}

// Muapi answers in a few shapes depending on the model.
export const outputUrl = (r) => r.outputs?.[0] || r.url || r.output?.url;

function apiKey() {
  if (process.env.MUAPI_API_KEY) return process.env.MUAPI_API_KEY;
  const path = `${homedir()}/.config/henry-short/muapi.json`;
  if (!existsSync(path)) throw new Error(`No key: set MUAPI_API_KEY or write {"api_key": "..."} to ${path}.`);
  return JSON.parse(readFileSync(path, "utf8")).api_key;
}

async function call(path, init, key) {
  const res = await fetch(`${API}/${path}`, { ...init, headers: { ...init.headers, "x-api-key": key } });
  if (!res.ok) throw new Error(`Muapi ${path}: HTTP ${res.status} ${(await res.text()).slice(0, 200)}`);
  return res.json();
}

async function generate(opts) {
  const key = apiKey();
  const m = MODELS[opts.model];
  const form = new FormData();
  form.append("file", new Blob([readFileSync(opts.image)]), basename(opts.image));
  const up = await call("upload_file", { method: "POST", body: form }, key);
  const imageUrl = up.url || up.file_url || up.data?.url;
  if (!imageUrl) throw new Error("Muapi upload returned no URL.");

  const body = { prompt: opts.prompt, aspect_ratio: "9:16", [m.imageField]: m.imageField === "images_list" ? [imageUrl] : imageUrl };
  const sub = await call(m.endpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }, key);
  const id = sub.request_id || sub.id;
  if (!id) throw new Error("Muapi returned no request id.");
  console.log(`broll: submitted ${opts.model}, request ${id}; polling (a clip takes 1–5 minutes)`);

  for (let i = 0; i < 300; i++) {
    await new Promise((r) => setTimeout(r, 3000));
    const r = await call(`predictions/${id}/result`, { method: "GET" }, key);
    const status = r.status?.toLowerCase();
    if (["failed", "error", "cancelled", "canceled"].includes(status)) throw new Error(`Muapi request ${id} ${status}: ${r.error ?? ""}`);
    if (["completed", "succeeded", "success"].includes(status)) return { id, url: outputUrl(r) };
  }
  throw new Error(`Muapi request ${id} still running after 15 minutes; check it at muapi.ai before re-running.`);
}

async function main() {
  const args = process.argv.slice(2);
  if (args.includes("--models")) {
    for (const [id, m] of Object.entries(MODELS)) console.log(`${id.padEnd(18)} ~$${m.usd}/clip  ${m.cleared ? "cleared" : "NOT cleared"}`);
    return;
  }
  const flag = (f) => (args.includes(f) ? args[args.indexOf(f) + 1] : undefined);
  const opts = {
    name: args[0]?.startsWith("--") ? undefined : args[0],
    model: flag("--model"),
    image: flag("--image"),
    prompt: flag("--prompt"),
    maxUsd: Number(flag("--max-usd")),
  };
  const manifest = JSON.parse(readFileSync(MANIFEST, "utf8"));
  const found = problems(opts, manifest);
  if (found.length) throw new Error(`Refusing to generate:\n- ${found.join("\n- ")}`);

  const { id, url } = await generate(opts);
  if (!url) throw new Error(`Muapi request ${id} completed with no output URL.`);
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Download of request ${id} failed: HTTP ${res.status}. The clip is paid for; fetch it from muapi.ai.`);
  mkdirSync("public/broll", { recursive: true });
  const file = `public/broll/${opts.name}.mp4`;
  writeFileSync(file, Buffer.from(await res.arrayBuffer()));

  // Re-read: another step may have touched the manifest during the minutes spent polling.
  const fresh = JSON.parse(readFileSync(MANIFEST, "utf8"));
  fresh[file] = {
    source: `Muapi ${opts.model} (${MODELS[opts.model].endpoint}), request ${id}, from ${opts.image}. Prompt: ${opts.prompt}`,
    licence: `muapi-output:${opts.model}`,
    ship: true,
    synthetic: true,
    usd: MODELS[opts.model].usd,
    generated: new Date().toISOString().slice(0, 10),
    note: "AI-generated video (docs/video-licensing.md). Realistic synthetic media: the kit turns on the AI labels (E3), and the short marks it on screen as an AI illustration (D4).",
  };
  writeFileSync(MANIFEST, JSON.stringify(fresh, null, 2) + "\n");
  console.log(`broll: ${file} written and declared in ${MANIFEST} (about $${MODELS[opts.model].usd}).`);
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch((e) => {
    console.error(`broll: ${e.message}`);
    process.exit(1);
  });
}
