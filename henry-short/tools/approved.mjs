// GUARDRAILS F1, checked before every platform step of docs/publishing.md: the owner's approval line
// must still describe the MP4 the kit rendered and the post text in publish/<slug>.json.
//
//   node tools/approved.mjs "Approve <slug> mp4 <hex> meta <hex> as private"
//
// Exit 0 and print the file to post; exit 1 with the reason. Run it again right before each
// platform, not once for all three: a re-render between TikTok and Instagram must stop Instagram.
import { existsSync, readFileSync } from "node:fs";
import { parseApproval, sha256 } from "./upload.mjs";

try {
  const a = parseApproval(process.argv.slice(2).join(" "));
  const mp4 = `out/${a.slug}/${a.slug}_9x16.mp4`;
  const meta = `publish/${a.slug}.json`;
  const bad = [];
  if (!existsSync(mp4)) bad.push(`${mp4} does not exist.`);
  else if (!sha256(readFileSync(mp4)).startsWith(a.mp4)) bad.push(`${mp4} changed after approval.`);
  if (!existsSync(meta)) bad.push(`${meta} does not exist.`);
  else if (!sha256(readFileSync(meta)).startsWith(a.meta)) bad.push(`${meta} changed after approval.`);
  if (bad.length) throw new Error(`Approval void (F1): ${bad.join(" ")} Rebuild with npm run kit and ask again.`);
  console.log(`approved: ${mp4} as ${a.visibility}${a.at ? ` at ${a.at}` : ""}`);
} catch (e) {
  console.error(e.message);
  process.exit(1);
}
