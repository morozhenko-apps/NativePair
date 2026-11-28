# NativePair Agent Guide

This file is the repository-level source of truth for automated development work.

## Operating rules

1. Read relevant documentation before changing code.
2. Classify work as either feature/refactor work or testing work.
3. For significant architecture, public API, data-model, security-boundary, or material UI/UX decisions, document options and obtain an explicit decision before implementation.
4. For reversible implementation details, decide autonomously, document the rationale where useful, and keep scope narrow.
5. Update documentation before code when behavior, architecture, or invariants change.
6. Keep commits atomic and use English Conventional Commit messages.
7. Never weaken tests to match defective behavior.
8. Prefer dependency injection and explicit interfaces over global state.
9. Never log message bodies, contact data, notification contents, phone numbers, or other personal payloads in normal diagnostics.
10. Keep the repository recoverable: another engineer should be able to continue from committed code and documentation alone.

## Branch policy

- Work lands on `dev`.
- `main` is updated only from a green, reviewed `dev` state.
- Long-lived branches are limited to `main` and `dev`.

## Current project phase

The current phase is protocol feasibility and foundation work. Do not build product UI around an unverified capability.

## Required reading

- `README.md`
- `docs/ARCHITECTURE.md`
- `docs/ROADMAP.md`
- `docs/TESTING.md`
- `docs/PRIVACY.md`
- `docs/DECISIONS.md`

## Repository housekeeping — 2026-10-24

The historical documentation cleanup preserved protocol contracts, test
inventories, branch maps and hardware records. Detailed receipts remain in Git
history. It did not establish physical microphone/uplink, notification,
recovery or full-package acceptance. Current requirements belong in
[testing](docs/TESTING.md) and [the roadmap](docs/ROADMAP.md).

## Repository hygiene and publication rules

These rules bind agents, contributors and automated processes. Preserve existing
engineering, Mode A/Mode B, architecture, testing and release requirements.

- One subject has one canonical document. Update its current contract and status
  in place. Do not add session journals, intermediate reports, CI/run histories,
  command transcripts or duplicate handoffs. Create a document only for a distinct
  durable contract, decision or necessary instruction. Consolidate/remove obsolete
  material after preserving decisions, open risks, necessary reproduction evidence
  and live links/anchors; do not move unnecessary content into archive folders.
- Issues are a product backlog: one concrete defect or missing capability, impact,
  safe reproduction, expected/actual behavior, acceptance and current status.
  Closed Issues retain the problem, concise result and material verification limits.
  PRs describe the resulting change and relevant validation. Update only when the
  result changes; close completed/obsolete operational work without hiding defects.
- Never publish agent prompts/transcripts, owner operational requests, unnecessary
  internal architecture discussions, raw terminal/diagnostic logs, repeated CI
  histories, exhaustive commit/build lists or private maintenance/release procedures
  in Issues, PRs, comments or other public material.
- Review code/comments/config, documentation, Wiki, Issues, PRs, Discussions,
  commit messages, release notes, CI logs/artifacts, screenshots and attachments.
  Exclude personal machine/user names and paths, private addresses/device IDs,
  private or unrelated projects, runner/server/storage topology, cloud resource
  and account identifiers, credential names/custody details without a necessary
  public integration purpose, secret values, PII, sensitive diagnostics and
  instructions for exploiting unfixed vulnerabilities. Do not remove required
  runtime configuration as a documentation cleanup.
- Preserve public product URLs, supported platforms, necessary setup/development
  instructions, authorship, licensing, useful contributions and upstream attribution.
  Store necessary sensitive audit/operational evidence only in an approved private
  security record or restricted storage. Never store secret values in Git, even
  private Git. Keep only the smallest useful reproducibility evidence.
- Before every commit or external update, inspect actual text, staged diff and
  attachments for exposure, duplication, stale/unverified claims and unnecessary
  infrastructure references. Stop spreading an actual exposure and notify the
  owner without quoting secret values; identify required revocation/rotation.
- Cleanup authority covers only verified owner-authored unnecessary material.
  Preserve third-party reports, useful discussion and contributions; obtain separate
  permission before deleting/rewriting them. Preserve necessary conclusions in
  their canonical owner before removing comments, and retain referenced Issue IDs.
- Check historical edits, Git history, old CI logs/artifacts and release notes
  separately. Editing or closing current records does not erase old revisions,
  clones, caches or notifications. Record inaccessible/remaining surfaces. Never
  force-push, rewrite shared history or delete releases/tags without separate
  authorization. Verify authorship and exact scope before any authorized deletion.
- Hygiene never weakens implementation, tests/coverage, reproducibility, risk
  analysis, known limitations, artifact integrity or release gates. Source checks,
  compilation, tests, advisory results and actual runtime acceptance are separate
  evidence; never report an unexecuted gate as passed.
- Audit every applicable dependency stack, including runtime, development, tests,
  build, packaging, deployment, CI and retained legacy tools. Use current advisories;
  distinguish version matches from reachable product impact. Record dependency
  paths, severity, fixed versions, upgrade risks and regression requirements in the
  private security record. Apply scoped compatible fixes, update affected lockfiles
  and re-audit; do not use blind upgrades, unjustified overrides or hidden findings.
- Review architecture-relevant source risks and CI least privilege, Action pinning,
  untrusted execution, secrets and artifact integrity. Do not add periodic workflows,
  external services or automatic checks without authorization; never disable required
  protections for a green result. Prefer controlled local review at least monthly,
  before release, after material dependency/CI/architecture/security changes and on
  relevant advisories. Review cadence does not authorize scheduled automation.
- Keep dated scope, checked revisions, tools/versions, confirmed findings, fixes,
  residuals, verification limits and next actions in the existing approved private
  security record. Do not publish detailed audit findings or add a report per run.
  Completion requires the applicable stable gates and explicit current/historical
  coverage; disclose missing evidence and known flaky checks separately.
