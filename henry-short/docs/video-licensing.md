# AI video B-roll licensing — which Muapi models may be used (GUARDRAILS D2, D4)

Status: checked 2026-11-20 from primary sources. **Runway I2V and Veo 3 Fast are cleared.** Wan 2.1
and Kling 2.1 are not, pending one answer each. Seedance is blocked. `tools/broll.mjs` runs only the
models whose `cleared` flag is set, and that flag changes only together with this file.

Not legal advice. Re-read the terms below before relying on a model again: they move, and
`docs/vo-licensing.md` records what happened the one time nobody re-read them.

## The chain

Clips come through [Muapi.ai](https://muapi.ai/terms) (Vadoo Internet Services Pvt Ltd, India), a
reseller. Its terms (dated 2025-07-02 on an earlier read; no date shown on 2026-11-20) say:

> Subject to these Terms and any applicable Third-Party Offering terms, you own the Outputs, and we
> assign to you any rights we may have in them. (§6)

> You are solely responsible for complying with their terms. (§7, third-party models)

So each model's own terms set the ceiling, and Muapi never says which upstream host serves a model.
§8 also bans deepfakes, disinformation and impersonation.

**Paid credits only.** Muapi gives new accounts "a small free credit allocation". Its terms give those
outputs the same rights, but D2 says no free-tier generators, so nothing made on starter credits is
published. Sandbox (`is_test: true`) keys return mock results and make no real clips.

## Verdicts

| Model (`npm run broll` id) | Verdict | ~$/clip | Why |
|---|---|---|---|
| `runway-i2v` | **CLEAR** | 0.15 | Runway does not restrict commercial use of outputs and allows API apps serving end users |
| `veo3-fast-i2v` | **CLEAR** | 0.60 | Google claims no ownership on both possible hosting paths; SynthID watermark always on |
| `wan2.1-i2v` | not cleared | 0.30 | Open weights are Apache-2.0, but Muapi may serve it from Alibaba Cloud, whose terms were not read |
| `kling2.1-std-i2v` | not cleared | 0.225 | API terms allow commercial use but bar resale without Kling's written consent; no proof Muapi has it |
| Seedance (BytePlus) | **BLOCKED** | — | BytePlus Model Services "are not available in the United States", end users included |

### Runway — CLEAR

[Terms of Use](https://runway.com/terms-of-use), last updated October 23, 2026, which cover the APIs.
Re-read directly on 2026-11-20:

> Subject to your compliance with the Agreement, the Company does not restrict your commercial use of
> your Outputs. (§4.4)

The API section lets developers make Runway "available to end users"; the "Powered by Runway" and
end-user-agreement duties fall on Muapi. §4.4 also lets Runway train on inputs and outputs, which
does not matter for public-domain stills. The [Usage Policy](https://runway.com/safety/usage-policy)
(March 6, 2026) forbids using "an image, video, or audio of another person without their permission".

### Veo 3 Fast — CLEAR, with conditions

[Gemini API Additional Terms](https://ai.google.dev/gemini-api/terms), effective March 23, 2026,
re-read directly on 2026-11-20: "Google won't claim ownership over that content."
[Google Cloud Service Specific Terms](https://cloud.google.com/terms/service-terms) §20(a), last
modified November 18, 2026, give the same answer for the Vertex path: Google "does not assert any
ownership rights" in generated output. Muapi's host for `veo3-fast` is unconfirmed; the Gemini API
dropped its Veo previews on Oct 22, 2026. Both Google paths give the same answer.

Conditions:
- The [Generative AI Prohibited Use Policy](https://policies.google.com/terms/generative-ai/use-policy)
  bans impersonating anyone "living or dead" without disclosure, and passing output off as
  human-made, in order to deceive. D4's on-screen tag and the platform labels are the disclosure.
- Every Veo clip carries an invisible SynthID watermark. Platforms may detect it and label the post
  as AI themselves; the labels are on already, so this changes nothing.

### Wan 2.1 — not cleared: one open question

The [model card](https://huggingface.co/Wan-AI/Wan2.1-I2V-14B-720P) says Apache 2.0 and "We claim no
rights over the your generate contents", and it bans spreading misinformation. That clears the open
weights. But if Muapi serves Wan through Alibaba Cloud Model Studio, Alibaba Cloud's service terms
apply instead, and those were not read. **To clear:** read those terms, or get Muapi to confirm that
it runs the open weights itself.

### Kling 2.1 Standard — not cleared: needs written confirmation

The [API Paid Service terms](https://kling.ai/document-api/guides/protocols/paid-service) (2026-04-21)
§6.4 say commercial use "is not restricted" and expect "downstream customers". But §8.2.3 and §10.3
forbid selling or transferring API access without Kling's written consent. The
[consumer terms](https://kling.ai/docs/user-policy) §4.6 forbid commercial use outright, and §4.5
requires a "Kling AI" credit. Which set binds depends on whether Muapi is an authorised reseller.
**To clear:** written confirmation from Muapi or Kling that Muapi resells the Kling API with consent.

### Seedance — blocked

[BytePlus Service Specific Terms](https://docs.byteplus.com/en/docs/legal/docs-service-specific-terms)
(updated 2026-11-19) §2(1) cover "customers, users and/or end users" and say "The BytePlus Model
Services are not available in the United States." §4.2.3 limits aggregator end users to video "for
their own use". A US LLC posting Seedance output through Muapi falls outside both, so it is not in
`tools/broll.mjs` at all.

## Rules that follow (GUARDRAILS D4)

- No recognisable real person in a prompt or an input still. Runway, Google, Kling and Muapi all
  restrict it, and C4 already does.
- No specific real event shown as if it were footage. A clip illustrates; the script and the tag say so.
- Every clip has the on-screen "AI illustration" tag, and every platform gets its AI label (see
  `docs/publishing.md`). The kit refuses a short with `broll/` clips and no tag.
- Each clip's request ID, model, prompt, source still and price are recorded in `public/SOURCES.json`
  by `tools/broll.mjs`, so a clip can be traced to the terms in force when it was made.

## Not checked here

YouTube, TikTok and Meta have their own rules on disclosing realistic synthetic video. The kit's
label steps follow their current public guidance; re-check at upload, as GUARDRAILS E3 says.
