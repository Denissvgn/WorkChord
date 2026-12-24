# Integration Tasks

Use this reference when the PM assigns you an integration task: combine several
member branches into one batch branch and one pull request. Every member was
implemented and independently reviewed on its own branch. Your job is a correct
combination, not new features. Integration is an ordinary task assigned to a
worker; an independent reviewer checks the merge resolution. A subtask of a
serial lane is not an integration task; see [Work on a serial
lane](#work-on-a-serial-lane).

## Contents

- [Build the batch branch](#build-the-batch-branch)
- [Resolve conflicts by kind](#resolve-conflicts-by-kind)
- [Reset generated directories exactly](#reset-generated-directories-exactly)
- [Verify the combined result](#verify-the-combined-result)
- [Write the batch description](#write-the-batch-description)
- [When CI fails or the base moves](#when-ci-fails-or-the-base-moves)
- [Finish](#finish)
- [Work on a serial lane](#work-on-a-serial-lane)

## Build The Batch Branch

The task names the base branch, the batch branch, and the member branches in
merge order. Stop and ask the PM when any of them is missing.

1. Fetch, then create the batch branch from the remote base, for example
   `git switch -c <batch> origin/<base>`. Clear the upstream the new branch
   inherited (`git branch --unset-upstream`) and push only with an explicit
   target (`git push -u origin <batch>`), so a plain push never reaches the
   base.
2. Merge each member in the given order with a merge commit, for example
   `git merge --no-ff --no-edit origin/<member>`. Never rebase, squash, or
   cherry-pick a member: the reviewer compares each member with the head that
   was reviewed.
3. Resolve each conflict inside that member's merge commit, by the rules below.
   Name the member in the merge message and add one line per resolved group of
   files, so the reviewer can find every decision.
4. Record the result of every merge (clean, or which files conflicted).

Never push to a member branch, never force-push one, and never push to the
base. The coordinator opens and merges the pull request.

## Resolve Conflicts By Kind

Decide each conflict by what the file is, in this order:

- **Generated artifacts**: if the project keeps generated documentation or
  other generated artifacts in the repository (output of a documentation
  generator, copies built from sources, lockfiles), take the base's copy and
  regenerate with the project's own tool after all merges. Never hand-merge
  generated text. When someone else runs that tool, such as a coordinator who
  regenerates documentation per pull request, leave the base's copy and say so
  in your report. If the project keeps no generated artifacts, skip this rule.
- **Ordered chains** (database migrations, numbered sequences whose entries
  name a parent): the result must be one linear chain. When two members add an
  entry on the same parent, renumber the later member's entry (identifier, file
  name, and parent pointer) so it follows the earlier one, and keep every
  identifier unique. Update the tests and assertions that name the chain head,
  or list the tables and columns the chain creates, to the combined result.
  Check the chain with the tool's own history or heads command after the last
  merge: exactly one head.
- **Generated fixtures** (API contract fixtures, client contracts, snapshot
  files, fingerprints a script computes): do not hand-merge. Regenerate them
  from the merged source with the repository's generator and commit the
  result. For a computed fingerprint, recompute it with the project's documented
  update command, which rewrites only the entries that changed and prints the
  differences. Read that output, commit the baseline file it writes, and accept
  the new value only when the policy it guards is the same as on both sides.
- **Translation catalogs**: keep both sides' keys, with no duplicates, and keep
  every language in step.
- **Real code**: keep both sides' intent. Read both members' descriptions and
  diffs before you edit. When the two changes cannot both hold, stop and report
  which members conflict and why; never guess, and never drop one side to make
  the merge clean.

## Reset Generated Directories Exactly

Skip this section when the project keeps no generated directories in the
repository. Otherwise, taking one side only for the conflicted files leaves a
mixed state: a member's edits to generated files that did not conflict stay in
the tree, and the result matches no run of the generator. After the last merge,
replace each generated directory with the base's copy exactly, then regenerate
or leave it to its owner:

```text
git rm -r -q --cached <generated-dir>
rm -rf <generated-dir>
git checkout origin/<base> -- <generated-dir>
git add -A <generated-dir>
git commit
```

Do the same after you merge the base into a branch that carries its own older
generated files: a generator can fail on a tree that mixes two generations.
Reset to the base after the merge, then regenerate.

## Verify The Combined Result

Test the batch at its final head, after the current base is merged in. Members
that each passed alone can still fail together:

- Start with the focused tests every member named in its description, on every
  database the project supports.
- Then run the project's full test suite, or name a completed, successful CI run
  that ran it for this exact head. Do this before the final review. A canceled
  or superseded run, or one that skipped a required check, does not count.
- Run all tests for the ordered chains you touched and every generator in its
  check mode.
- When any member touched the interface, run the type check, the full lint, and
  the full frontend suite once; rerun a timed-out file alone and report both
  runs.

Fix only integration breakage: a failure that exists because members meet. When
a member's own test fails the same way on that member's branch, report it with
the member's name instead of fixing it. End what you started, as in [Leave
nothing behind](claim-run-and-task-state.md#leave-nothing-behind).

## Write The Batch Description

Write it where the coordinator asks:

1. One opening paragraph that names the batch and its base.
2. One section per member, in merge order: its title, then its own
   description without its closing attribution line.
3. An "Integration" section: each conflict and how you resolved it, any
   renumbered chain entries, regenerated files, and the combined test results
   with exact commands and outcomes.

A hosting service limits a pull-request description; GitHub accepts at most
65,536 characters. When the full text is longer, keep the opening, a one-line
list of members, and the Integration section in the description, and put each
member's section in its own comment on the pull request. Give the coordinator
one file per comment and say in the description where each member's details
are.

## When CI Fails Or The Base Moves

The coordinator may bring you back:

- **CI failed.** Read the failing jobs' logs, find which member's area fails,
  make the smallest fix on the batch branch, rerun the focused tests, and push.
  When a member is broken beyond a small fix, name the member to drop instead of
  rewriting it. When the log shows no fault in the work, such as a failed setup,
  push nothing: give the coordinator the run link, the failed stage and the
  first error. It decides on a rerun.
- **The base moved or conflicts.** Merge the base into the batch branch with
  the same rules, reset any generated directories to the base after the merge,
  verify again with the full tests, and push. Report the base commit you merged,
  the merge commit and the new head as full SHAs; a submission lists the merge
  commit with your other commits and names the new head. Do the same on any other
  pull request branch the coordinator asks you to refresh. In a serial lane the
  merge commit belongs to no subtask's range. When open batches share generated
  files, every merge into the base can make the others conflict, so expect this
  loop.

Each push replaces the head, so CI starts again. Report the later commits as in
[Submit](claim-run-and-task-state.md#submit); the PM decides what the reviewer
rechecks. Never force-push to make the history look tidy.

## Finish

Report the batch branch, its head commit, the base commit it contains, the
members merged in order, each conflict and its resolution, the head of every
ordered chain you touched, the test results, and anything you could not resolve.
Name the WorkChord defects you noticed as candidate Triage items.

## Work On A Serial Lane

In a serial lane the parent task has one batch branch, and its subtasks are
committed on it one after another; there is no integration task. When your
task is one of these subtasks:

1. **Start from the head you are given.** The brief or the coordinator names the
   batch branch and the exact commit to start from. Check out that branch, confirm
   its head is that commit, and stop and ask when it is not. Another worker may have
   used the working copy before you, so do the rest of [Check before you
   write](claim-run-and-task-state.md#check-before-you-write) too. The commits below
   your start commit belong to earlier subtasks: do not change them and do not count
   them as your work.
2. **Commit with your trailer.** End every commit message with
   `WorkChord-Task: WC-<task-id>` for your own subtask. Never rebase, amend or
   squash commits on the batch branch, yours after review included.
3. **Report your range.** Your base is the commit you started from, and your
   head is your last commit. Report both full SHAs, and send them at submit as
   `base_commit_url` and `commit_url`, with every commit of the range in
   `commit_urls`. Under a supervising coordinator that keeps the WorkChord
   state, put them in your report instead. The reviewer reviews exactly that
   range. Report the model and client you actually ran on, and anyone else who
   contributed to the range. The task's routing states the plan, not what ran;
   when they differ, say so.
4. **Fix an earlier subtask only when you are assigned to.** A follow-up for an
   earlier subtask is a new commit on top of the branch with that subtask's
   trailer, and it is reported as a new range for that subtask.
5. **Push only when told to.** The coordinator decides when the batch branch
   is pushed and opens the one pull request for the whole batch.
