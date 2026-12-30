# Review Paper Workflow

> 한국어: [README.ko.md](README.ko.md)

This repo holds the tooling and conventions I built with Claude Code to draft and audit a 26-page Korean-language undergraduate review paper ("저온 플라즈마와 합성 미생물의 융합 기반 플라스틱 분해 기술 리뷰", *A Review of Plastic Degradation Technology Based on the Fusion of Non-Thermal Plasma and Synthetic Microorganisms*) through 152 revision cycles, v85 to v237. The manuscript itself is not included, because it is an unpublished student thesis and may be submitted later. What I put here is the reusable part: a Claude Code Skill that audits a `.docx` draft with 8 parallel agents, a deterministic scanner and rule file that stop recurring defects from coming back, and the version/patch convention that ties a change history of scripts to an immutable document archive.

---

## Why this exists

A later analysis of the project's own edit history (`playbooks/README.md`) found that from v85 to v236 the paper went through 263 applied change-specs, 1,847 paragraph-level edits, and 19 full audit rounds. Of those edits, 80% (1,469 of 1,847) were overwritten by a subsequent edit. The same class of defect recurred up to 14 times, and one incorrect numeric value stayed in for 34 versions before it was caught.

The rules already existed. Korean particle spacing after foreign-language terms was documented, with a table, in the audit skill's own style guide, and it still recurred 9 times, because writing a rule down did not mean it was checked on every version. That is what `playbooks/` is for. When a defect type recurs twice, it moves from a paragraph of prose into a script check that runs on every version.

---

## What Claude Code did here

Claude Code had four roles in this project, and as the author I decided what to accept in every one of them.

- Patch scripts: it wrote the one-off `patch_v{N}_to_v{N+1}.py` for each version bump from a JSON change-spec, and never edited the working `.docx` in place.
- 8-axis audit: the `paper-final-check` Skill dispatches 8 parallel agents (Korean grammar/AI-isms, Figure/Table integrity, logic/transitions, reference-PDF verification x2, terminology/units, citation format/italics, math/numerics) over the same draft.
- Dual-team cross-verification: in `--dual-team` mode, a high-recall adversarial team and a high-precision charitable team audit the same document independently, then cross-verify each other's findings before anything is reported as confirmed.
- Playbook scanner: it wrote and extended `playbooks/check.py`, converting recurring judgment calls into deterministic, stdlib-only regex checks once a defect type had recurred twice.

Claude never approved its own output. I reviewed every audit finding, every patch, and every stage of triage, and accepted or rejected it before the next version shipped.

---

## Repository map

| Path | What it is |
|---|---|
| `skills/paper-final-check/` | The Claude Code Skill: `SKILL.md`, `README.md`, `assets/` (rule references), `prompts/` (per-agent instructions), `scripts/` (docx/PDF pre-extraction helpers), `templates/` (report formats) |
| `playbooks/` | `check.py` (deterministic scanner, 9 auto-checkable rules, "zero matches" gate), `RULES.md` (23 accumulated rules with recurrence counts), `OPEN_ITEMS.md`, `README.md` |
| `scripts/snapshot.py` | Per-version regression check: `--check` runs 3 in-memory checks, `--all` writes milestone artifacts and runs 5 cross-checks |
| `conventions/` | `tracks-README.md` (the change-spec/version schema), `project-CLAUDE.md` (the per-project instruction file Claude Code read at the start of every session) |
| `samples/` | One real audit output (`audit-report-v229.md`, `professor-eval-v229.md`) and one real change-spec (`track-spec-sample.json`) |
| `paper/ABSTRACT.md` | English translation of the abstract and table of contents (the manuscript itself is not included) |

---

## The workflow, one version

1. A new change-spec is written as `tracks/track_{ID}_{slug}.json`. It describes what should change and why, and carries a `target_version`.
2. A one-off patch script, `scripts/patch_v{N}_to_v{N+1}.py`, applies that change-spec to the previous `.docx` and produces `v{N+1}.docx`. The `.docx` is never edited in place.
3. `scripts/snapshot.py v{N+1} --check` runs immediately. It is a fast, in-memory structural regression check (tracks applied, permanent callouts present, font family consistent).
4. `playbooks/check.py` runs against the extracted text and requires "zero matches" for every mechanically-checkable rule in `RULES.md`.
5. `paper-final-check` dispatches its 8 agents for the remaining judgment calls that a regex can't make. On a final or high-stakes version, `--dual-team` runs two independent teams over the same draft and cross-verifies their findings before merging.
6. I triage the merged report (Critical/Major/Minor plus a professor-style evaluation) and decide what to accept, defer, or reject. Rejections and deferrals get written back into `playbooks/OPEN_ITEMS.md` so the next audit doesn't rediscover them.
7. Accepted findings become the next change-spec, and the cycle repeats at `v{N+2}`.

---

## Numbers

| Metric | Value |
|---|---|
| Manuscript length | 26 pages |
| Version range | v85 → v237 (152 versions) |
| Track (change-spec) JSON files | 268 |
| Archived `.docx` versions | 231 |
| Scripts in the original project | 326 |
| Full audit rounds | 19 |
| Change-specs behind the recurrence analysis (v85 → v236) | 263 |
| Paragraph-level edits analyzed | 1,847 |
| Edits later overwritten by a subsequent edit | 80% (1,469 / 1,847) |
| Worst single-defect recurrence | 14 times |
| Longest-surviving incorrect value | 34 versions |

---

## Sample outputs

`samples/` holds one real, unedited audit: `audit-report-v229.md` and `professor-eval-v229.md`, produced in `--dual-team --simjongseol` mode (8 axes, 25 agents total). The result was Critical 0 / Major 0 / 13 Minor. The adversarial team initially raised 2 Major claims about a numeric conversion in the text (a source-paper batch attribution and a purity assumption). An independent adjudicator re-read the cited source PDF directly and rejected both as phantom findings, so the manuscript's original wording was correct and the audit's first pass was wrong. The 13 confirmed Minor items were mostly numeric-formatting consistency, citation attribution, and Korean AI-tell style patterns, and none blocked publication readiness. `samples/track-spec-sample.json` is one real change-spec in the format documented in `conventions/tracks-README.md`.

---

## Reusing the skill

`skills/paper-final-check` is a self-contained Claude Code Skill. To use it in another project:

1. Copy the folder into `~/.claude/skills/paper-final-check/` (available in every project) or `<project>/.claude/skills/paper-final-check/` (scoped to one project).
2. In Claude Code, run `/paper-final-check paper.docx` (or just `/paper-final-check` in a directory with one `.docx`).
3. Optional flags: `--dual-team` (two teams cross-verify each other), `--simjongseol` (this project's tracks/patch/snapshot convention), `--figures` (render reference-PDF figure pages for visual verification), `--quick` / `--agents 7`, `--lang en`.

The Skill is read-only. It produces a report and stepwise fix prompts, and never edits the manuscript itself.

---

## What is not here

- The manuscript (`.docx`), at any version (unpublished student thesis, may be submitted later).
- The reference PDFs the audit agents verified claims against.
- The 300+ one-off `patch_v{N}_to_v{N+1}.py` scripts and `track_*.json` change-specs. One real change-spec is kept in `samples/`.

---

## License

MIT. It applies to the tooling in this repository (skill, scripts, conventions). The manuscript is not included and is not covered.
