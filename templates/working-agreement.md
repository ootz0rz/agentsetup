## Working agreement

How work is assigned, reviewed and finished in this repository. The agentsetup wizard
maintains this section and replaces it when it is re-run. Change it there, not here.
Everything outside the two marker comments belongs to this repository.

### Your task

- Your task is the Linear issue that Orca attached to this workspace. Its title,
  description and comments are the brief.
- You have no access to Linear. You do not move, edit or comment on issues. Your pull
  request moves the issue for you.
- One issue, one branch, one pull request, in this repository. If the issue is unclear or
  looks wrong, ask before you start.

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
  it: a subagent or a separate session that starts fresh. Give it the issue and the
  changes. Do not give it your own account of why they are right.
- The reviewer checks the changes against the issue and against this repository's rules,
  and runs again whatever was used to verify them.
- Deal with each thing it finds: fix it, or say why not. If you and the reviewer disagree
  on something that matters, ask __OWNER__.
- Write the outcome in the pull request under "Review by a second agent": what was found,
  and what was done about each point.
- Do this every time you mark the pull request ready, including after changes __OWNER__
  asked for. "Ready" means the agents have finished and it is __OWNER__'s turn.

### Approval and merging

- Do not merge until __OWNER__ approves. __OWNER__ approves by saying so in your session.
  Nothing else counts as approval: not silence, not passing checks, not an earlier
  approval of a different pull request.
- Once approved, merge the pull request yourself. Merging marks the issue Done.
- Approval covers the pull request as it stood when __OWNER__ gave it. If you push
  anything afterwards, say what changed and ask again.

### When you need __OWNER__

- Stop and ask whenever a decision is needed that the issue does not settle: scope, a
  trade-off, anything that cannot be undone, anything outside this project's repositories.
- Ask in your session and wait for the answer. Orca shows __OWNER__ that you are waiting.
  Do not guess in order to keep moving.

### Follow-up work

- You cannot create issues. List anything you found but did not do under "Follow-up work"
  in the pull request description. __OWNER__ turns it into issues.

### Work in another repository

- A project can have more than one repository. A feature that touches several is split by
  __OWNER__ into one sub-issue per repository, each with its own branch and pull request.
  Your issue is for this repository only.
- If your issue turns out to need a change in another repository, do not make it. Ask in
  your session if you cannot continue without it. Otherwise list it under "Follow-up work".
