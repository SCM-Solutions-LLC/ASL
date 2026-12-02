// GUARDRAILS B1, the mechanical half: every core claim already made, so a new topic can be checked
// against them before any research starts. Prints each script's hook (its first sentence) and the
// titles posted or queued from it.
//
//   npm run claims
import { existsSync, readFileSync, readdirSync } from "node:fs";

const titles = {};
for (const dir of ["publish", "review"]) {
  if (!existsSync(dir)) continue;
  for (const f of readdirSync(dir).filter((f) => /^[a-z0-9-]+\.json$/.test(f))) {
    const m = JSON.parse(readFileSync(`${dir}/${f}`, "utf8"));
    const vo = m.script ?? f.slice(0, -5).replace(/-(cutout|calm)$/, "");
    if (m.title) (titles[vo] ??= new Set()).add(m.title);
  }
}

for (const f of readdirSync("script").filter((f) => f.endsWith(".txt")).sort()) {
  const vo = f.slice(0, -4);
  const spoken = readFileSync(`script/${f}`, "utf8").split("\n---\n")[0].replace(/\s+/g, " ").trim();
  const hook = spoken.match(/^.*?[.?!](\s|$)/)?.[0].trim() ?? spoken.slice(0, 160);
  console.log(`${vo}\n  hook: ${hook}`);
  for (const t of titles[vo] ?? []) console.log(`  title: ${t}`);
}
