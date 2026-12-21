# 2026-12-21: A default setup check, GitHub cleans up branches, and labels only from a screen

Five decisions that came out of the first real run and were built into the wizard the same
day. The full list of what that run showed is [wizard-updates.md](../wizard-updates.md).

## 1. A default setup check, in place of the end-to-end step

**Context.** The wizard's end-to-end step told H to invent a test issue. The one he used
"was heavy handed" (H), and nothing recorded which stages passed. H: "Let's make some sort
of default test we can include as part of wizard's info, for the new task, that we can use
to quickly test with e2e."

**Decision.** The wizard carries one fixed issue text, "Setup check: REPO". H creates the
issue in Linear and starts an agent on it from Orca. The agent is given nothing else, so it
has to read the issue itself. The issue's eight steps make it: comment on the issue, add one line
to `.agentsetup/checks.md`, open a draft pull request, ask H a question and wait, get a
second agent's review, report what its `orca` can reach and what the network proxy answers,
mark the pull request ready, and merge once approved. H approved the text on 2026-12-21:
"this version looks good".

Afterwards the wizard asks H to tick what he saw, nine things, and saves the answer with
the date. The ninth was added later the same day, after the
[terminal agents](2026-12-21-terminal-agents.md) rule, at H's word ("yes ideally"): the
reviewer ran in its own Orca terminal, and that terminal was closed afterwards. `status` shows it. A new command, `check`, runs it at any time; one issue per
repo.

**Left out on purpose.** Nothing destructive: no force-push, no moved tag. No branch
clean-up by the agent (decision 2). No test that the agent can create an issue (H: "I also
don't care to test if the agents can create a test issue").

**The wizard creates the issue.** H, 2026-12-21: "yes ideally the wizard creates the
task". It runs `orca linear create` on the computer it is on, with the title, the
description from a file, the team's key, the project's exact name and the status Todo.
It asks for the key and the name once and keeps them in the project file. It remembers
the issue it made, so running `check` again while the agent works does not make another;
the next check after the ticks gets a new one. If Orca's command line is not on PATH, or
Orca refuses, it prints the text and copies it, as before. The command's flags come from
Orca's CLI reference and from issues in Orca's repo; none of it has run against a real
Orca (roadmap C47).

## 2. GitHub deletes a branch when its pull request merges

**Context.** H asked whether agents can clean up their branches. They could: the token has
Contents, read and write. Claude proposed both that and GitHub's own setting. H: "didn't we
want to make github responsible for branch cleanup? … then e2e test shouldn't tell agent
to do it."

**Decision.** GitHub does it, through the repo setting "Automatically delete head
branches". The wizard asks once per repo, default yes, and sets it (H: "it should probably
just do it for user if they want it"). A no is remembered. The working agreement tells the
agent to leave branches to GitHub, and the setup check looks for the branch being gone
"with nobody having deleted it". H switched it on for `lotus-workspace` by hand first, and
it read back as on.

**Why.** One setting, no agent involved, nothing to forget.

## 3. By-hand labels come only from a screen or a current vendor page

**Context.** Four times that night Claude named a menu or a switch that was not there:
"Settings -> SSH -> Add Target", "Test, then Save", a setting from October's release notes,
and a Linear path. Each came from memory or from an older page.

**Decision.** A by-hand step names a label only if it was read off H's screen or off the
vendor's page for the version in use. Every by-hand step says which versions its labels
were seen on, and says what was not seen on a screen. When the screen differs, the user
answers no and looks; nobody guesses. The rule is in `CLAUDE.md`.

## 4. A yes/no prompt waits for Enter, and "Is this done?" defaults to no

**Context.** The prompts took the answer on the key itself. A stray Enter then answered the
next question with its default, and the default for "Is this done?" was yes. H's summary
table read "done" for every by-hand step of a run in which several had not worked.

**Decision.** Both. A step is marked done only by typing `y` and Enter.

## 5. The wizard checks that an agent cannot reach this repo

**Context.** The wizard asks for a token limited to the project's repos and cannot see what
was ticked on GitHub's page. On the first run the token also covered `agentsetup`: `gh repo
view ootz0rz/agentsetup` worked from inside the sandbox. This is the one repo the design
keeps out of every agent's reach, and it has no rulesets.

**Decision.** After the clone, the wizard asks the sandbox whether it can see the repo the
wizard itself lives in, taken from this folder's git remote. If it can, the wizard says
what that means and how to take the repo out of the token. It does not stop: the user can
record that the reach is deliberate.

H, 2026-12-21, on his own token: "yea it was on purpose for now, it's fine". Recorded in
`projects/lotus-workspace.toml`. This repo's rule now reads "out of an agent's reach
unless H says otherwise". Said once, so it is on record: this repo has no rulesets, so
with that token an agent can push to its `main`, and rewrite or delete its branches. It
cannot delete the repo or change its settings. Whether to give this repo the two rulesets
is roadmap H40.

## 6. The wizard's own files are committed; progress stays where it is

`projects/<name>.toml` holds a project's definition and its progress; `machines/<host>.toml`
holds what was set up on one computer. Neither holds a secret. H asked whether they let him
recreate a sandbox or set one up on another computer. They do: the definition is what a
rebuild runs from, on this computer or another. One wrinkle on a second computer: the
token's date is in the shared file, so the wizard would think the token is set there, and
`rotate` has to be run once.

H, 2026-12-21: "commit it all", and on moving per-computer progress out of the project
file: "No need to move progress, it's fine as is". Both files are committed, in a commit of
their own.

## Not built: a disk size for the sandbox

The list had "consider asking for the sandbox's disk size" (W12). `sbx create` 0.57.0 has
no flag for it; the sizes come from two environment variables or an `sbx` setting, at
creation only. H: the need is `lotus-workspace`'s, "not for all agents in general, so
should not be part of the setup script for now". The numbers and the way to change them
are in that repo's `docs/dev-environment-notes.md`.
