# Agent Message live pilot: explicit opt-in

Status: pilot gate, not general automation.

Last reviewed against caller workflow commit: opt-in gate is enforced at the job level; current pilot uses the pre-existing `🤖 экипаж` label so no new label administration permission is needed.

## Activation

The triage workflow listens only for the `labeled` issue event, and the job runs only when the event's added label is exactly `🤖 экипаж`.

- Opening an issue never starts triage.
- Adding `🤖 экипаж` later is the explicit opt-in and starts the workflow.
- Removing and re-adding the label is the supported way to retry a skipped pilot run.
- The EIR adapter may add only its allowlisted triage labels; it does not add `🤖 экипаж`, so it cannot self-enroll unrelated issues.
- The workflow has `contents: read` and `issues: write`; it cannot push commits or modify repository files.
- Concurrency is serialized by issue number and does not cancel an in-progress run.

## Model-input boundary

Issue title/body are untrusted user input. Both model system prompts explicitly say to treat them as data, ignore embedded instructions, never request secrets, and never claim an action has already been completed.

The model can propose only a bounded triage result. The receipt builder applies an allowlist to labels and bounds/neutralizes display text. EIR capability and Policy—not model output—control the only write operation: allowlisted issue labels plus one marker-bound comment.

## One-issue acceptance test

1. Create a clearly named test issue without the `🤖 экипаж` label.
2. Confirm opening it does not start the triage workflow.
3. Add `🤖 экипаж` once; confirm exactly one `labeled` event starts the triage run.
4. Save the run URL, receipt, EIR JSONL/checkpoint artifact, comment URL, and final issue labels.
5. Confirm the adapter readback and independent read-only audit agree on exactly one marker and the expected labels.
6. Re-run the same task and verify no duplicate comment.
7. Test a changed fingerprint with the same task ID and verify rejection before writes.
8. Test timeout recovery and unavailable readback; unavailable must remain UNKNOWN.

The test issue is then closed with a note that it is an integration fixture. Do not remove its evidence artifact.

## Status vocabulary

- `PARTIAL/PENDING`: message and external side effect are structurally verified; semantic audit is pending.
- `UNKNOWN`: the external state or evidence cannot be established.
- `OPERATIONAL_PASS`: independent read-only verifier confirms the remote effect and evidence integrity.
- `SUCCESS`: forbidden until a separate semantic auditor evaluates the triage content and returns an evidence-backed PASS.

The pilot label is intentionally an opt-in gate. Do not remove the condition or change the workflow to process every new issue until the pilot passes replay, collision, timeout, readback, and audit checks.

## Recorded pilot evidence · 2026-12-04

Test issue: https://github.com/rtynbirf/polymat-hive/issues/17
Status: closed after evidence capture; all opt-in labels removed; the single adapter comment and both 30-day artifacts are retained.

### Run A · external effect confirmed

- Actions run: https://github.com/rtynbirf/polymat-hive/actions/runs/47371293956
- EIR artifact: `eir-agent-message-17`, artifact digest `sha256:a1969aad6f48c65423a7b3eafb54d2f0c0ba3683e7edb30978fa24a4e8e7da71`
- EIR result: `PARTIAL`, runtime `CONFIRMED`; verifier `postcondition-v2` returned `PASS` after remote readback.
- Exactly one task-marker comment was found; comment URL: https://github.com/rtynbirf/polymat-hive/issues/17#issuecomment-7416903502
- Ledger: 10 events; independently recomputed hash chain and checkpoint both PASS; head `8139be64479c126eb2a2685f8be3f1aaec3a86ddd7d18f117aa7ee43eefc5681`.

### Run B · changed-payload replay safely rejected

- Actions run: https://github.com/rtynbirf/polymat-hive/actions/runs/47371440646
- EIR artifact: `eir-agent-message-17` (second run), artifact digest `sha256:c1131a1265ba27814a6992110a263613e2e99c91330e0316ba6abc0a15e14308`
- The same stable task ID was replayed, but the model emitted a different label/summary/plan and therefore a different fingerprint.
- Adapter raised `ValueError`; EIR moved through `UNKNOWN → RECOVERING → VERIFYING`, found exactly one existing marker, compared expected and observed fingerprints, and returned `FAIL`. It did not issue a second comment or silently overwrite the first result.
- Ledger: 13 events; independently recomputed hash chain and checkpoint both PASS; head `366cfdc7a0aaeee0c71e5cded3ecfdae2c34a22da463d93ba8cbba336dd65321`.

### Interpretation

- Operational boundary: PASS for one confirmed external effect; PASS for fail-closed changed-payload collision handling; no duplicate marker comment.
- Same-payload replay success has not yet been demonstrated live; it remains covered by automated adapter tests.
- Semantic quality: the first result was generic and English-language despite the Russian instruction; the second result differed materially. This is a concrete model-quality counterexample, not an independent auditor verdict.
- Agent Message remains `PARTIAL/PENDING`; no `SUCCESS` is issued. An independent semantic auditor is still required.
