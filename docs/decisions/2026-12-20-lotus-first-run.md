# 2026-12-20: lotus-workspace is overhauled from a first-run brief

_Changed in part by [2026-12-21-agents-read-linear.md](2026-12-21-agents-read-linear.md): the agent now reads its Linear issue itself, and the brief was corrected on 2026-12-21._

## Context

`lotus-workspace` was built around a setup H has retired: a container called `lotusdocker`,
two repos with `sandbox pull` between them, commits straight to `main`, and tracking only
in `docs/`. Seven files outside its history folders describe that setup as current, and
`docs/phase-workflow.md` says "we don't use feature branches". The wizard adds the working
agreement to the repo but does not rewrite the repo's own guidance.

## Decision

H, 2026-12-20:

- "lotus-workspace needs to have its stuff overhauled, but I'm ok with having some sort of
  first-run.md doc in there that we write, that I can then point the agent to get started
  with on the overhaul"
- Asked whether `ootz0rz/lotus` is retired for good: "yes"
- On tracking until he decides what moves to Linear: "agent can propose but i just want to
  get it set up and get working on the repo as soon as possible with the new structure"
- On the first task: "first task will be to plan and fix and get our working relationship
  started in the new structure; discussion first, then implementation after we agree on a
  plan"
- On putting the brief into the repo: "you do it and commit"

So:

1. The overhaul is the agent's first task, and it starts from `docs/first-run.md` in
   `lotus-workspace`.
2. The task has three steps: look and try; agree a plan with H in the session; carry it
   out. Nothing in the repo changes before H agrees to the plan.
3. The aim is the shortest path to normal work under the new structure. Improvements that
   are not needed for that become follow-ups.
4. `docs/roadmap.md`, `docs/phases/` and `docs/retros/` keep their jobs for now. The agent
   may propose moving more into Linear, and moves nothing unless H agrees in the plan.
5. `ootz0rz/lotus` is retired.

## What was done

- The brief was committed to H's clone of `lotus-workspace` as `docs/first-run.md`: commit
  `552321b` on `main`, authored as `Claude <noreply@anthropic.com>`, **not pushed**. One
  file added, nothing else touched. H pushes it; the sandbox clones from GitHub, so the
  agent does not see the brief until he does.
- H gave delete permission for that folder so that git could remove its own lock files.
  Nothing of H's was deleted.

## Why a brief in the repo, and not a long issue

- The agent has no access to Linear. Whatever it needs has to be in the repo or in the
  text Orca hands it.
- The brief has to say which document wins when they disagree, and it has to be findable
  from inside the repo for as long as the stale docs are.
- It deletes itself: the last pull request of the overhaul removes it.

## Alternatives

- **A first task that only writes a plan**, with H turning the plan into issues before
  any change. This was the first draft. H chose plan, discuss, then implement in one task.
- **Let the wizard rewrite the repo's `CLAUDE.md`.** Turned down earlier: that text is the
  repo's own guidance ([wizard revision](2026-12-20-wizard-revision.md)).

## Learnings

- The helper shell that reaches H's desktop sees 177 files in `lotus-workspace` as
  modified. It is a line-ending difference between that Linux shell and H's Windows git,
  not a change: nothing was staged, and only `docs/first-run.md` was committed.
- The repo's live site is deployed from tags. That led to
  [tag protection](2026-12-20-tag-protection.md).
