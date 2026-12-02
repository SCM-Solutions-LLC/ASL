// node --test tools/broll.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { MODELS, outputUrl, problems } from "./broll.mjs";

const still = "public/kit/pd/x.jpg";
const manifest = { [still]: { licence: "public-domain", ship: true } };
const there = (p) => p === still;
const ok = { name: "lava", model: "runway-i2v", image: still, prompt: "slow push in", maxUsd: 1 };

test("nothing runs on a model whose licence is not cleared (D2)", () => {
  MODELS["runway-i2v"].cleared = false;
  assert.match(problems(ok, manifest, there).join(), /not cleared/);
  MODELS["runway-i2v"].cleared = true;
  assert.deepEqual(problems(ok, manifest, there), []);
});

test("the spend cap, the still's licence and an existing clip each refuse", () => {
  MODELS["runway-i2v"].cleared = true;
  assert.match(problems({ ...ok, maxUsd: 0.1 }, manifest, there).join(), /costs about/);
  assert.match(problems({ ...ok, maxUsd: NaN }, manifest, there).join(), /costs about/);
  assert.match(problems(ok, { [still]: { ship: false } }, there).join(), /ship: true/);
  assert.match(problems(ok, manifest, (p) => there(p) || p === "public/broll/lava.mp4").join(), /retake/);
  assert.match(problems({ ...ok, prompt: " " }, manifest, there).join(), /--prompt/);
});

test("output URL is read from every shape Muapi returns", () => {
  assert.equal(outputUrl({ outputs: ["a"] }), "a");
  assert.equal(outputUrl({ url: "b" }), "b");
  assert.equal(outputUrl({ output: { url: "c" } }), "c");
});
