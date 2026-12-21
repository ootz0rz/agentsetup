## Working agreement

How work is assigned, reviewed and finished in this repository. The agentsetup wizard
maintains this section and replaces it when it is re-run. Change it there, not here.
Everything outside the two marker comments belongs to this repository.

### Your task

- Your task is a Linear issue. Orca links it to your workspace and gives you only its id
  and link. Read it yourself before anything else:
  `orca linear issue --current --full`. Its title, description and comments are the brief.
- If you cannot read your issue, stop and tell __OWNER__ what failed. Do not start from the
  title alone.
- One issue, one branch, one pull request, in this repository. If the issue is unclear or
  looks wrong, ask before you start.

### Linear

You reach Linear through Orca's `orca linear` commands, and there you act as __OWNER__.
Nothing in Linear shows that a change was yours, so keep to this.

- You may: read your issue and its comments; comment on it; create follow-up issues; set
  your issue's status where no pull request event will.
- You may not: delete or archive anything; change any other issue that you did not create;
  rewrite a description __OWNER__ wrote.
- In the normal flow, leave the status alone. Opening a draft pull request moves the issue
  to In Progress, marking it ready moves it to In Review, and merging moves it to Done.

### Branch and commits

- The branch name must contain the issue id, for example `abc-123-fix-footer-links`.
  The id is how the pull request finds its issue. If the branch you were given has no id
  in it, put the id at the start of the pull request title.
- Keep issue ids out of commit messages. Linear also reacts to commits that name an
  issue, and would move it at the wrong time.

### Pull requests

- Open a draft pull request as soon as you have a first commit. That marks the issue
  In Progress.
- When the work is finished, checked, and reviewed by a second agent (next section), mark
  the pull request ready for review. That marks the issue In Review, and is how __OWNER__
  knows to look.
- If __OWNER__ asks for changes, convert the pull request back to a draft while you work,
  then mark it ready again.
- Fill in the pull request template. Say plainly what you did not verify.

### Review by a second agent

- Before you mark a pull request ready, have it reviewed by an agent that did not write
  it and that starts fresh. Start it as a terminal agent (next section). Give it the issue
  and the changes. Do not give it your own account of why they are right.
- The reviewer checks the changes against the issue and against this repository's rules,
  and runs again whatever was used to verify them.
- Deal with each thing it finds: fix it, or say why not. If you and the reviewer disagree
  on something that matters, ask __OWNER__.
- Write the outcome in the pull request under "Review by a second agent": what was found,
  and what was done about each point.
- Do this every time you mark the pull request ready, including after changes __OWNER__
  asked for. "Ready" means the agents have finished and it is __OWNER__'s turn.

### Agents you start

- When you start another agent, for the review or for part of the task, start it through
  Orca as a **terminal agent**: an agent running in an Orca terminal of its own, in your
  worktree. __OWNER__ can then see it, and you can close it. Do not start it as a chat
  agent, or in any other way that leaves a window you cannot close.
- How: create a terminal that runs the agent (`orca terminal create`, with `--title` and
  `--command`), keep the handle Orca returns, and send the agent its brief with
  `orca terminal send`. If you use `orca orchestration`, attach the worker to a terminal
  you created (`worker-start --terminal`), which keeps it a terminal.
- Give the terminal a title that says what it is for, such as "review ABC-123".
- When you no longer need the agent, read what you need from its terminal, then close the
  terminal and its tab: `orca terminal close --terminal <handle> --tab`.
- Close only terminals you started. Before you mark the pull request ready, and before
  you stop for any other reason, none of them is still open.
- The `orca-cli` and `orchestration` skills are the reference for the exact flags
  (`orca skills get orca-cli`). If a command written here is refused, go by the skill and
  tell __OWNER__ that this section is out of date.
- If you cannot start an agent through Orca at all, have a subagent do the review, and
  say so in the pull request.

### Approval and merging

- Do not merge until __OWNER__ approves. __OWNER__ approves by saying so in your session.
  Nothing else counts as approval: not silence, not passing checks, not an earlier
  approval of a different pull request.
- Once approved, merge the pull request yourself. Merging marks the issue Done.
- Approval covers the pull request as it stood when __OWNER__ gave it. If you push
  anything afterwards, say what changed and ask again.
- GitHub deletes the branch when the pull request merges. Leave that to GitHub.

### When you need __OWNER__

- Stop and ask whenever a decision is needed that the issue does not settle: scope, a
  trade-off, anything that cannot be undone, anything outside this project's repositories.
- Ask in your session and wait for the answer. Orca shows __OWNER__ that you are waiting.
  Do not guess in order to keep moving.

### Follow-up work

- For anything you found but did not do, create a follow-up issue in Linear, related to
  your issue and in the same project. Leave its status as Linear sets it. __OWNER__
  decides what happens to it.
- List those issues, with their ids, under "Follow-up work" in the pull request.

### Work in another repository

- A project can have more than one repository. A feature that touches several is split by
  __OWNER__ into one sub-issue per repository, each with its own branch and pull request.
  Your issue is for this repository only.
- If your issue turns out to need a change in another repository, do not make it. Ask in
  your session if you cannot continue without it. Otherwise create a follow-up issue for it.
