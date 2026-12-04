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
