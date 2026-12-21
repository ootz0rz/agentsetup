# 2026-12-20: The wizard is revised to the Linear and Orca design

_Changed in part by the records of 2026-12-21: [agents read Linear](2026-12-21-agents-read-linear.md), [Orca's skills](2026-12-21-orca-skills.md), [the setup check and the run's fixes](2026-12-21-setup-check-and-run-fixes.md), [terminal agents](2026-12-21-terminal-agents.md)._

## Context

The first wizard (commit `70c3771`) built a tracking design H rejected: status labels copied
onto a GitHub project board by a workflow, with a token that reached every repo on the
account. Since then the design changed: tasks moved to Linear, Orca tells H when an agent
needs him, a project became one sandbox holding one or more repos, and agents lost the
Issues permission. The outline for a revised wizard was written into
[architecture §7](../architecture.md#revised-outline) and H answered its open points.

## Decision

H, 2026-12-20:

- "Commit as is, then start changes"
- "Yes agreed agents.md is where it all goes, claude.md is just a pointer"
- Earlier the same day: "For a project with several repos, yea I think one sandbox that
  holds them all. And yes we can switch to doing all task management in Linear for now",
  and "I'm ok with sbx storing at default folder for VDIs for now."

What was done on that instruction:

1. **Baseline commit.** Everything in the repo as it stood was committed as `70c3771` on
   `main`, authored as `Claude <noreply@anthropic.com>`. Not pushed. The repo had no git
   identity configured; H's other repos mark agent commits with their own author, so this
   one does too. H can re-author it before pushing.
2. **The wizard was rewritten** to the outline. Removed: the `board` command and all
   project-board code, status labels, the board-sync workflow, the `BOARD_TOKEN` step, the
   issue form, linking a repo to a board, adding issues to a board. Added: the `machine`
   command, several repos per project, the working agreement, the guided Linear steps, the
   end-to-end check.
3. **`templates/board-sync.yml` and `templates/task.yml` were deleted.** H granted delete
   permission for this folder for that purpose. Both remain in `70c3771`.
4. **The revision was left uncommitted** in the working folder, so that `git diff` shows
   all of it and H commits it himself.

## Why

- A project file lists repos, not a repo, because a Linear project is not a repo (H: "at
  minimum a project will have one repo. But there might be cases where a project will have
  multiple repos").
- The working agreement goes into each repo because an agent has no Linear key and no other
  way to learn the rules: the branch name carries the issue id, the pull request moves the
  issue, and a question in the session is how H gets flagged.
- It goes in as a marked section, and `CLAUDE.md` gets a marked block, so that a repo's own
  text is never rewritten and a re-run can update the wizard's part alone.
- The `CLAUDE.md` block contains the line `@AGENTS.md`. Claude Code does not read
  `AGENTS.md`; a link alone would leave a Claude agent without the agreement.

## Added without being asked

These go beyond the agreed outline. Each is small, and each is listed so H can reverse it.

| Addition | Why | Reversible by |
|---|---|---|
| A read-only check that `sbx` holds no global GitHub secret, in `machine` and before a sandbox is created | Found while checking `sbx`'s docs: a sandbox with no token of its own uses the global one. That would undo "one token, only this project's repos" without anyone noticing | Removing two `run_step` lines |
| The working agreement says "H merges. Do not merge your own pull request." | The outline says the agent marks a pull request ready "when you want H's review". The token would allow a merge. Waiting on H (roadmap H25) | Editing `templates/working-agreement.md` |
| The working agreement says how a task that spans repos is handled | A project can have several repos. Waiting on H (H25). Not tested with Linear (C27) | Same |
| A `CLAUDE.md` is created when a repo has none | Otherwise a Claude agent in that repo never sees the agreement | Editing `wanted_claude` |
| Pairing Orca on the other devices moved from `project` to `machine` | It is done once per computer, not once per project | — |
| Sandbox names may not contain periods | `sbx` allows them, but the sandbox is reached as `NAME.sbx` | Editing `NAME_RE` |
| All repos are checked before anything is changed, and a new project is saved only after that | A typo in the second repo used to leave the first one changed and a project file behind | — |

_Added 2026-12-20, later the same day:_ H answered the two rows marked "Waiting on H". The
merge line became "merge once H approves", and the spanning-repos line became "one issue is
for one repo, with sub-issues". See
[2026-12-20-merge-and-sub-issues.md](2026-12-20-merge-and-sub-issues.md). H also ran both
dry runs on the desktop; they passed ([facts](../facts.md#the-wizard-on-hs-desktop)).

## Alternatives

- **Rewrite a repo's `CLAUDE.md` so it is only a pointer, moving its text into
  `AGENTS.md`.** Not done by the wizard. That text is the repo's own guidance; moving it is
  an edit to review, not a setup step. For `lotus-workspace` it is part of the first agent
  task.
- **A separate file for the working agreement**, linked from `AGENTS.md`. Turned down: H
  said `AGENTS.md` is where it all goes, and one file is one thing to read.
- **Commit the revision as well.** Not done. H asked for the baseline commit; this repo's
  rule is that H commits.
- **Pass `--force` to `sbx secret set` when replacing a token.** Not done: the flag is
  documented but untried here, and `sbx` asking before it overwrites a token is not a bad
  thing.

## Learnings

- **The first version's `sbx exec` call was probably wrong and nothing had caught it.** It
  ran `sbx exec NAME bash -lc ...`. Docker's own example separates the command with `--`.
  Without it, `-lc` may be read as a flag of `sbx`. The stand-in `sbx` accepted either, so
  the offline tests passed. A stand-in only proves what it was written to check.
- **`sbx` changed its flags, prompts and output in 0.48.0** (October 2026), two months
  before the first wizard was written. Re-reading the CLI reference before the rewrite is
  what turned up the `--`, the name rules and the global-secret fallback. The rule in
  `CLAUDE.md`, "check what the tool does today", applies to code as well as design.
- **`sbx create` was run with its output captured.** The first sandbox downloads an image.
  A captured command would have looked frozen for minutes, and any question it asked would
  have been invisible. It now runs with its output shown.
- **Docker's pages disagree** on whether a global secret reaches sandboxes that already
  exist. They agree that new sandboxes get it, which is the part that matters here.
- **Two test-script mistakes cost time and were not bugs in the wizard:** a yes/no prompt
  submits on the key itself, so sending the key plus Enter shifts every later answer by
  one; and a prompt is drawn twice, once when asked and once when answered. The same first
  mistake was made when testing the first version. It is now written down here.
- **What the offline tests cover:** every command; dry runs changing nothing; re-runs
  skipping finished steps; a repo with its own `AGENTS.md`, `CLAUDE.md` and pull request
  template; Windows line endings kept; a repo added later; a rebuilt sandbox; a first-
  version project file; a token near expiry; and refusals for a missing repo, a repo
  without admin rights, repos with two owners, a reserved name, an old `sbx`, and a
  computer with no `sbx` or no `gh`. The clone script was also run in real `bash` with
  recording stand-ins for `gh` and `git`.
- **What they do not cover:** real GitHub, real `sbx`, Windows, Orca, Linear. See roadmap
  C13 and C31–C34.
