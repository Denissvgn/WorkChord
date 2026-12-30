"""Whose branch, worktree, commit or pull request it is, when several stand on the saved commit."""

import json
import shutil

import httpx
import pytest

from app.cli.iteration_ci import load_json
from tests.support.saved_work import SavedWorld, said
from tests.test_iteration_delivery import fleet  # noqa: F401
from tests.test_iteration_release import REPO, commit, git


PROPOSAL, UNCLEAR = ("authorize_recovery", "pm"), ("reconcile_pull_request", "pm")
CHANGES, NEWER = ("settle_changes", "pm"), ("settle_branch", "pm")
TASKS = ("GET", "/projects/9/tasks")


class Situation:
    """One saved commit on the attempt's branch `work`, one commit after `before`, and what else stands around it."""

    def __init__(self, world, task_id=41, suffix=""):
        self.world, self.task_id, self.suffix = world, task_id, suffix
        self.tree, self.before = world.branch(self.name("work"), "one.txt")
        self.commit = world.save(task_id, commit=commit(self.tree, "two.txt"))

    def name(self, name):
        return name + self.suffix

    def git(self, *args):
        return git(self.world.root, *args)

    def gone(self, name="work"):
        """Take the attempt's branch and its worktree away here."""
        self.git("worktree", "remove", "--force", str(self.tree))
        self.git("branch", "-D", self.name(name))

    def later(self):
        """Go on from the saved commit in the attempt's worktree."""
        return commit(self.tree, "later.txt")

    def branch(self, name="other-task", at=None, *, tree=False):
        if not tree:
            return self.git("branch", self.name(name), at or self.commit)
        path = self.world.host.home / f"tree {self.name(name)}"
        self.git("worktree", "add", "-q", "-b", self.name(name), str(path), at or self.commit)
        return path

    def detached(self):
        path = self.world.host.home / f"detached{self.suffix}"
        self.git("worktree", "add", "-q", "--detach", str(path), self.commit)
        return path

    def publish(self, name="other-task", number=9, *, at=None, **facts):
        head = at or self.commit
        self.world.publish(self.name(name), head)
        if number:
            self.world.pull(number + self.task_id - 41, self.name(name), head, **facts)

    def link(self, *names):
        for name in names:
            self.world.link(self.task_id, "branch", branch=self.name(name))

    def link_pull(self, number):
        self.world.link(self.task_id, "pull_request", number=number + self.task_id - 41)

    def elsewhere(self, kind="branch", *, nested=False, **facts):
        """Another task of the project links something, as the project's tree shows it."""
        task = {"id": 77, "external_links": [self.world.linked(kind, **facts)], "children": []}
        self.world.elsewhere.append({"id": 70, "external_links": [], "children": [task]} if nested else task)

    def step(self, *extra):
        return self.world.step(self.task_id, *extra)

    def settle(self, **changes):
        self.world.settle(self.task_id, **changes)


@pytest.fixture
def world(fleet):  # noqa: F811
    return SavedWorld(fleet)


@pytest.fixture
def at(world):
    return Situation(world)


def proposed(row):
    return said(row), row["proposal"]["branch"], row["proposal"]["pull_request"]


# -- which branch ------------------------------------------------------------------------------------


def attempts_branch_published(at, number=7):
    """The attempt's branch is linked, ends before the commit at the remote, and is not here."""
    at.link("work")
    at.publish("work", number, at=at.before)
    at.gone()


def predecessor(at):
    at.branch("predecessor", at.before)
    at.publish("predecessor", at=at.before)
    at.link_pull(9)


def only_the_other(at):
    at.gone()
    at.branch()
    at.publish()


def both_published(at):
    at.publish("work", 7)
    at.branch()
    at.publish()


# What stands around the commit, the line, the proposed branch and pull request, and the words that the row has to have.
WHICH = {
    "linked, not published": (
        lambda at: (at.link("work"), at.branch(), at.publish()), PROPOSAL, None, None,
        ["other-task (not linked", "pull request 9 is a draft"]),
    "both published, no link": (
        both_published, UNCLEAR, None, None, ["work (not linked", "other-task (not linked", "request 7 ", "request 9 "]),
    "only the other one": (only_the_other, PROPOSAL, "other-task", 9, ["Only Git names other-task"]),
    "only the other one, of another task": (
        lambda at: (only_the_other(at), at.elsewhere(branch="other-task")), UNCLEAR, None, None,
        ["links it to task 77", "link the attempt's branch"]),
    "only the other one, its draft of a subtask": (
        lambda at: (only_the_other(at), at.elsewhere("pull_request", number=9, nested=True)), UNCLEAR, None, None,
        ["links it to task 77", "link the attempt's branch"]),
    "three here, none published": (lambda at: (at.branch(), at.branch("third")), PROPOSAL, None, None, ["publishes a new one"]),
    "both here, one with a closed pull request": (
        lambda at: (at.branch(), at.world.pull(9, "other-task", at.commit, state="CLOSED")), UNCLEAR, None, None,
        ["work (not linked", "other-task (not linked", "Pull request 9 "]),
    "of both tasks": (
        lambda at: (only_the_other(at), at.elsewhere(branch="other-task"), at.link("other-task")), PROPOSAL, "other-task", 9,
        ["WorkChord links other-task to this task by a branch link"]),
    "a linked draft of the other one": (
        lambda at: (at.branch(), at.publish(), at.link_pull(9)), UNCLEAR, None, None, 
        ["work (not linked", "other-task (linked only by pull request 9"]),
    "a predecessor's draft, linked too": (
        lambda at: (at.link("work"), predecessor(at)), UNCLEAR, None, None,
        ["work (linked by a branch link", "predecessor (linked only", "request 9 "]),
    "a predecessor's draft": (predecessor, UNCLEAR, None, None, ["work (not linked", "predecessor (linked only", "request 9 "]),
    "a predecessor's draft on another host": (
        lambda at: (at.link("work"), predecessor(at), at.gone(), at.detached()), UNCLEAR, None, None,
        ["work (linked by a branch link, not here at the commit", "predecessor (linked only", "request 9 "]),
    "only a predecessor's draft": (
        lambda at: (predecessor(at), at.gone(), at.elsewhere("pull_request", number=9)), UNCLEAR, None, None,
        ["predecessor (linked only by pull request 9", "before the commit"]),
    "behind, by a branch link": (
        attempts_branch_published, PROPOSAL, "work", 7, ["links work to this task by a branch link", "ends before the commit"]),
    "both linked, one published": (
        lambda at: (at.link("work", "other-task"), at.branch(), at.publish()), UNCLEAR, None, None,
        ["work (linked", "other-task (linked", "request 9 "]),
    "the attempt's went on": (
        lambda at: (at.later(), at.branch(), at.publish()), UNCLEAR, None, None,
        ["work (not linked, here with newer commits", "other-task (", "request 9 "]),
    "only the target linked": (
        lambda at: (at.link("main"), at.branch(), at.publish()), UNCLEAR, None, None,
        ["work (not linked", "other-task (not linked", "request 9 "]),
    "by its draft, of another task": (
        lambda at: (at.publish("work", 7), at.link_pull(7), at.elsewhere(branch="work")), UNCLEAR, None, None,
        ["links it to task 77 too"]),
    "by its draft": (
        lambda at: (at.publish("work", 7), at.link_pull(7)), PROPOSAL, "work", 7, ["links work to this task only by pull request 7"]),
    "a linked draft beside a linked branch that is not here": (
        lambda at: (at.link("work"), at.gone(), at.branch(), at.publish(), at.link_pull(9)), UNCLEAR, None, None,
        ["other-task (linked only", "request 9 ", "work (linked by a branch link, not here at the commit"]),
    "a linked draft, the attempt's went on": (
        lambda at: (at.later(), at.branch(), at.publish(), at.link_pull(9)), UNCLEAR, None, None,
        ["work (not linked", "other-task (linked only", "request 9 "]),
    "behind, of another task too": (
        lambda at: (attempts_branch_published(at), at.elsewhere(branch="work")), UNCLEAR, None, None,
        ["work (linked", "links it to task 77 too"]),
    "behind, beside another link": (
        lambda at: (attempts_branch_published(at), at.link("old")), UNCLEAR, None, None,
        ["work (linked", "request 7 ", "old (linked by a branch link, not here at the commit, not at the remote"]),
}
# The project's tasks are one large answer, so they are read only when nothing nearer decides.
ASKS = {"only the other one", "only the other one, of another task", "only the other one, its draft of a subtask", "behind, by a branch link",
        "by its draft, of another task", "by its draft", "behind, of another task too"}


@pytest.mark.parametrize("case", WHICH)
def test_which_branch_is_the_attempts(at, case):
    arrange, line, branch, number, words = WHICH[case]
    arrange(at)
    row = at.step()
    assert said(row) == line, row
    assert ("proposal" in row) is (line == PROPOSAL)
    text = row["branch_note"] if line == PROPOSAL else row["blocker"]
    assert [word for word in words if word not in text] == [], text
    if line == PROPOSAL:
        assert proposed(row)[1:] == (branch, number) and row["saved"]["branch"] == branch and row.get("pull_request") == number
        assert ("has to be linked to this task before the requeue" in text) is (branch is None)
        assert ("before the commit." in text) is case.startswith("behind")
    else:
        assert at.commit in text or at.before in text
        assert "main (" not in text
        assert "Unlink from this task" in text and "link the attempt's branch" in text
        # Only a branch link names the branch to create. A linked draft can be somebody else's.
        assert "`git branch predecessor" not in text and "`git branch other-task" not in text
    assert ("task 77" in text) is ("another task" in case or "subtask" in case)
    assert at.world.asked.count(TASKS) == (case in ASKS)


def test_a_task_list_that_cannot_be_read_holds_until_the_branch_is_linked(at):
    only_the_other(at)
    at.world.hooks.append(lambda request, path: httpx.Response(503, json={}) if path == TASKS[1] else None)
    row = at.step()
    assert said(row) == ("retry_readback", "coordinator") and "branch link" in row["blocker"]
    assert row["retry_when"] == "In the next pass, or when the attempt's branch is linked to this task"
    at.settle(branches=["other-task"])
    assert proposed(at.step()) == (PROPOSAL, "other-task", 9)


def test_a_renamed_branch_is_continued_when_it_is_linked(at):
    at.link("work")
    at.git("branch", "-m", "work", "work-2")
    at.publish("work-2", 7)
    row = at.step()
    assert proposed(row) == (PROPOSAL, None, None) and "work-2 (not linked" in row["branch_note"] and "request 7 " in row["branch_note"]
    assert "has to be linked to this task before the requeue" in row["branch_note"]
    at.settle(branches=["work-2"])
    assert proposed(at.step()) == (PROPOSAL, "work-2", 7)


# -- what the texts may say --------------------------------------------------------------------------


def wrong_link(at):
    """The only branch link names a predecessor's published branch, which does not hold the commit."""
    at.branch("predecessor", at.before)
    at.publish("predecessor", at=at.before)
    at.link("predecessor")


@pytest.mark.parametrize("arrange,line", [
    (lambda at: None, UNCLEAR), (lambda at: leave_a_file(at.tree), CHANGES), (lambda at: at.later(), NEWER)], ids=["branch", "files", "newer"])
def test_no_step_names_a_branch_of_somebody_else(at, arrange, line):
    wrong_link(at)
    arrange(at)
    row = at.step()
    assert said(row) == line and f"`git branch <name> {at.commit}`" in row["blocker"] and "git branch predecessor" not in row["blocker"]


def test_two_linked_branches_name_no_branch_for_the_step(at):
    at.link("work", "old")
    at.later()
    row = at.step()
    assert said(row) == NEWER and f"`git branch <name> {at.commit}`" in row["blocker"]


def test_a_branch_link_that_was_asked_about_is_no_way_out(at):
    """The linked branch ends before the commit, so the other tasks count for it, and their list cannot be read."""
    attempts_branch_published(at)
    at.world.hooks.append(lambda request, path: httpx.Response(503, json={}) if path == TASKS[1] else None)
    row = at.step()
    assert said(row) == ("retry_readback", "coordinator") and row["retry_when"] == "In the next pass"
    assert "Whether another task links work cannot be read" in row["blocker"] and "branch link" not in row["blocker"]


def test_a_note_without_a_branch_says_what_was_looked_up(at):
    at.publish("work", 7)
    at.later()
    at.branch()
    row = at.step()
    assert proposed(row) == (PROPOSAL, None, None)
    note = row["branch_note"]
    assert note.startswith("No branch that ends at the commit here is at the remote") and "No branch of the attempt" not in note
    assert "work (not linked, here with newer commits, not looked up at the remote)" in note
    assert "has to be linked to this task before the requeue" in note


def test_a_note_for_a_linked_branch_that_is_not_published(at):
    at.link("work")
    note = at.step()["branch_note"]
    assert note.startswith("No linked branch is at the remote") and "has to be linked to this task before the requeue" in note
    assert "Left as they are" in note and "work (linked by a branch link" in note


# -- a Git that is too old ----------------------------------------------------------------------------


@pytest.mark.parametrize("refused", ["merge-tree --write-tree", "worktree list --porcelain -z"])
@pytest.mark.parametrize("status", [1, 129])
def test_an_old_git_names_the_version_that_works(at, refused, status):
    """The first `git` on the path refuses one command, as a version does that does not know it yet."""
    decision, real = at.world.decide(), shutil.which("git")
    wrapper = at.world.fleet.root / "bin" / "git"
    wrapper.write_text(f'#!/bin/sh\ncase "$*" in "{refused}"*) echo "usage: git" >&2; exit {status} ;; esac\nexec "{real}" "$@"\n')
    wrapper.chmod(0o755)
    row = at.step(*decision)
    assert said(row) == ("restore_checkout", "host owner") and "Git 2.38" in row["blocker"] and at.world.writes == []
    assert row["retry_when"] == "In the next pass"
    wrapper.unlink()
    assert said(at.step(*decision)) == ("begin_attempt", "worker")


# -- whose changes and newer commits -------------------------------------------------------------------


def leave_a_file(tree):
    path = tree / "left.txt"
    path.write_text("left")
    return path


def test_changes_on_another_branch_are_left_alone_and_named(at):
    at.link("work")
    left = leave_a_file(at.branch("stacked", tree=True))
    decision = at.world.decide()
    row = at.step()
    assert "stacked (not linked, here at the commit, uncommitted changes" in row["branch_note"]
    row = at.step(*decision)
    assert (row["next_action"], row["checkout"]) == ("begin_attempt", "clean") and left.read_text() == "left"


def test_a_worktree_of_another_branch_proves_nothing_for_the_checkout(at):
    at.link("work")
    at.git("worktree", "remove", str(at.tree))
    at.branch("stacked", tree=True)
    row = at.step(*at.world.decide(checkout="clean"))
    assert said(row) == PROPOSAL and row["blocker"].endswith("It differs in checkout")
    row = at.step(*at.world.decide())
    assert (row["next_action"], row["checkout"]) == ("begin_attempt", "not_seen")


def test_a_detached_worktree_can_be_anybodys(at):
    at.link("work")
    tree = at.detached()
    left = leave_a_file(tree)
    row = at.step()
    assert said(row) == CHANGES and "detached" in row["blocker"] and "Nobody can tell whose changes they are" in row["blocker"]
    # The named step: a branch of its own.
    git(tree, "checkout", "-q", "-b", "theirs")
    row = at.step()
    assert proposed(row) == (PROPOSAL, None, None) and row["checkout"] == "clean" and left.read_text() == "left"
    left.unlink()
    git(tree, "checkout", "-q", "--detach")
    at.git("worktree", "remove", str(at.tree))
    row = at.step()
    assert said(row) == PROPOSAL and row["checkout"] == "not_seen"


def test_changes_beside_two_unlinked_branches_name_the_link(at):
    left = leave_a_file(at.branch("stacked", tree=True))
    row = at.step()
    assert said(row) == CHANGES and "the worktree of stacked" in row["blocker"] and "link the attempt's branch" in row["blocker"]
    at.settle(branches=["work"])
    row = at.step()
    assert said(row) == PROPOSAL and row["checkout"] == "clean" and left.exists()


@pytest.mark.parametrize("what", ["files", "newer"])
def test_a_renamed_branch_still_holds_its_own(at, what):
    at.link("work")
    at.git("branch", "-m", "work", "work-2")
    if what == "files":
        leave_a_file(at.tree)
        row = at.step()
        assert said(row) == CHANGES and "the worktree of work-2" in row["blocker"]
        return
    at.later()
    row = at.step()
    assert said(row) == NEWER and row["blocker"].startswith("work-2 has newer commits")
    assert f"`git branch work {at.commit}`" in row["blocker"]
    at.git("branch", "work", at.commit)
    row = at.step()
    assert proposed(row) == (PROPOSAL, None, None) and "work-2 (not linked, here with newer commits" in row["branch_note"]


def test_a_wrong_link_does_not_hide_the_changes(at):
    at.branch()
    at.link("other-task")
    leave_a_file(at.tree)
    row = at.step()
    assert said(row) == PROPOSAL and row["checkout"] == "not_seen"
    assert "work (not linked, here at the commit, uncommitted changes" in row["branch_note"]


def test_commits_of_another_branch_are_not_the_attempts(at):
    at.publish("work", None)
    commit(at.branch("stacked", tree=True), "more.txt")
    at.gone()
    row = at.step()
    assert said(row) == NEWER and row["blocker"].startswith("stacked has newer commits") and "link the attempt's branch" in row["blocker"]
    at.settle(branches=["work"])
    row = at.step()
    assert proposed(row) == (PROPOSAL, "work", None) and "stacked (not linked, here with newer commits" in row["branch_note"]


def test_another_branch_at_the_commit_does_not_hide_the_attempts_newer_commits(at):
    at.link("work")
    at.later()
    at.branch("stacked")
    row = at.step()
    assert said(row) == NEWER and row["blocker"].startswith("work has newer commits") and "stacked" not in row["blocker"]


@pytest.mark.parametrize("linked", [True, False])
def test_newer_commits_at_the_remote_of_another_branch(at, linked):
    if linked:
        at.link("work")
    tree = at.branch(tree=True)
    later = commit(tree, "more.txt")
    git(tree, "reset", "-q", "--hard", at.commit)
    at.publish(number=None, at=later)
    row = at.step()
    if linked:
        assert proposed(row) == (PROPOSAL, None, None) and f"at {later} at the remote, with newer commits" in row["branch_note"]
    else:
        assert said(row) == UNCLEAR and "work (" in row["blocker"] and "other-task (" in row["blocker"]


def test_a_linked_draft_of_a_later_branch_is_unlinked(at):
    at.link("work")
    tree = at.branch("stacked", tree=True)
    later = commit(tree, "more.txt")
    at.git("worktree", "remove", str(tree))
    at.git("branch", "-D", "stacked")
    at.publish("stacked", at=later)
    at.link_pull(9)
    row = at.step()
    assert said(row) == NEWER and row["blocker"].startswith("stacked has newer commits")
    assert "unlink that branch and its pull request" in row["blocker"]
    at.settle(pulls=[9])
    assert proposed(at.step()) == (PROPOSAL, None, None)


# -- whose pull request ----------------------------------------------------------------------------------


def test_a_forks_branch_of_the_same_name_is_not_taken(at):
    at.link("work")
    at.publish("work", None)
    at.world.pull(9, "work", at.commit)
    at.world.pulls[-1].update(isCrossRepository=True, headRepository={"nameWithOwner": "someone/fork"})
    row = at.step()
    assert said(row) == UNCLEAR and "Pull request 9" in row["blocker"] and "comes from another repository" in row["blocker"]


@pytest.mark.parametrize("linked", [True, False])
def test_a_draft_into_another_branch_than_the_target_is_not_continued(at, linked):
    at.publish("work", 7)
    at.world.pulls[-1]["baseRefName"] = "predecessor"
    if linked:
        at.link_pull(7)
    row = at.step()
    assert said(row) == UNCLEAR and "proposal" not in row
    assert "Pull request 7 of work" in row["blocker"] and "goes into predecessor, and its base has to be the target main" in row["blocker"]


def test_a_merged_head_that_contains_the_commit_has_delivered_it(at):
    """The branch went on elsewhere before the merge, and is deleted at the remote."""
    at.link("work")
    head = at.git("commit-tree", "-p", at.commit, "-m", "Later", f"{at.commit}^{{tree}}")
    at.world.pull(7, "work", head, state="MERGED", draft=False)
    at.link_pull(7)
    row = at.step()
    assert said(row) == ("requeue_by_hand", "pm") and f"Pull request 7 of work at {head} has delivered {at.commit}" in row["blocker"]


def test_a_merge_into_another_branch_delivers_nothing(at):
    at.link("work")
    at.world.pull(9, "work", at.commit, state="MERGED")
    at.world.pulls[-1]["baseRefName"] = "predecessor"
    row = at.step()
    assert said(row) == UNCLEAR and "is merged into predecessor, not into the target" in row["blocker"]


@pytest.mark.parametrize("linked", [False, True])
def test_a_merged_pull_request_of_any_branch_has_delivered_the_commit(at, linked):
    at.link("work")
    at.branch()
    at.world.pull(9, "other-task", at.commit, state="MERGED")
    if linked:
        at.link_pull(9)
    row = at.step()
    assert said(row) == ("requeue_by_hand", "pm") and "Pull request 9 of other-task" in row["blocker"]
    assert ("WorkChord does not link it to this task" in row["blocker"]) is not linked


def test_pull_requests_of_other_branches_do_not_hold(at):
    at.link("work")
    at.branch()
    at.world.pull(9, "other-task", at.commit, state="CLOSED")
    at.branch("stacked")
    at.publish("stacked", 8, draft=False)
    assert proposed(at.step()) == (PROPOSAL, None, None)


# -- the named steps lead out ----------------------------------------------------------------------------


def branch_at_the_commit(at):
    at.git("branch", "-f", "work", at.commit)


def changes_of_the_other_one(at):
    at.gone()
    leave_a_file(at.branch(tree=True))


def closed_pull_request(at):
    at.link("work")
    at.world.pull(7, "work", at.commit, state="CLOSED", link=41)


def moved_aside(at):
    at.git("branch", "aside", "work")
    git(at.tree, "reset", "-q", "--hard", at.commit)


# The situation, its line, the step, and the branch and pull request of the proposal after it.
OUT = {
    "changes of the other one": (
        changes_of_the_other_one, CHANGES, lambda at: (at.settle(branches=["work"]), branch_at_the_commit(at)), None, None),
    "another task's": (
        lambda at: (only_the_other(at), at.elsewhere(branch="other-task")), UNCLEAR, lambda at: at.settle(branches=["work"]), None, None),
    "behind and not here": (
        lambda at: (attempts_branch_published(at, None), at.branch()), UNCLEAR, branch_at_the_commit, "work", None),
    "newer commits": (lambda at: (at.link("work"), at.publish("work", None), at.later()), NEWER, moved_aside, "work", None),
    "closed pull request": (
        closed_pull_request, UNCLEAR, lambda at: (at.settle(without=["work"], pulls=[7]), at.git("branch", "-m", "work", "work-b")), None, None),
    "two links": (WHICH["both linked, one published"][0], UNCLEAR, lambda at: at.settle(without=["other-task"], pulls=[9]), None, None),
    "a linked draft that is the attempt's": (
        WHICH["a linked draft of the other one"][0], UNCLEAR, lambda at: at.settle(branches=["other-task"]), "other-task", 9),
    "a predecessor's draft": (WHICH["a predecessor's draft, linked too"][0], UNCLEAR, lambda at: at.settle(pulls=[9]), None, None),
}


@pytest.mark.parametrize("case", OUT)
def test_the_named_step_leaves_the_line(at, case):
    arrange, line, act, branch, number = OUT[case]
    arrange(at)
    assert said(at.step()) == line
    remote = git(at.world.bare, "for-each-ref"), json.dumps(at.world.pulls)
    act(at)
    assert proposed(at.step()) == (PROPOSAL, branch, number)
    assert (git(at.world.bare, "for-each-ref"), json.dumps(at.world.pulls)) == remote
    if case == "changes of the other one":
        assert (at.world.host.home / "tree other-task/left.txt").exists()


def test_a_link_can_show_newer_commits_first(at):
    WHICH["the attempt's went on"][0](at)
    assert said(at.step()) == UNCLEAR
    at.settle(branches=["work"])
    row = at.step()
    assert said(row) == NEWER and row["blocker"].startswith("work has newer commits")
    moved_aside(at)
    assert proposed(at.step()) == (PROPOSAL, None, None)


def test_an_unlinked_draft_leaves_two_branches_without_a_link(at):
    WHICH["a linked draft of the other one"][0](at)
    assert said(at.step()) == UNCLEAR
    at.settle(pulls=[9])
    row = at.step()
    assert said(row) == UNCLEAR and "work (not linked" in row["blocker"] and "other-task (not linked" in row["blocker"]
    assert "request 9 " in row["blocker"]
    at.settle(branches=["work"])
    assert proposed(at.step()) == (PROPOSAL, None, None)


# -- the decision ------------------------------------------------------------------------------------------


@pytest.mark.parametrize("published,name,value", [
    (True, "branch", "other-task"), (True, "branch", None), (True, "pull_request", 9), (True, "pull_request", "7"),
    (False, "branch", ...), (False, "pull_request", ...)])
def test_a_decision_names_the_branch_and_its_draft(at, published, name, value):
    if published:
        at.link("work")
        at.publish("work", 7)
    row = at.step(*at.world.decide(**{name: value}))
    assert said(row) == PROPOSAL and row["blocker"].endswith(f"It differs in {name}") and at.world.writes == []
    assert proposed(row)[1:] == (("work", 7) if published else (None, None))


def test_a_branch_that_left_the_remote_changes_the_decision(at):
    at.link("work")
    at.publish("work", None)
    decision = at.world.decide()
    git(at.world.bare, "update-ref", "-d", "refs/heads/work")
    row = at.step(*decision)
    assert said(row) == PROPOSAL and row["blocker"].endswith("It differs in branch") and at.world.writes == []


def test_a_branch_that_only_git_names_is_missing_on_another_host(at):
    at.publish("work", None)
    at.git("worktree", "remove", str(at.tree))
    decision = at.world.decide()
    # The second host has the commit and no branch at it.
    at.git("branch", "-D", "work")
    row = at.step(*decision)
    assert said(row) == PROPOSAL and row["blocker"].endswith("It differs in branch") and at.world.writes == []
    at.settle(branches=["work"])
    row = at.step(*at.world.decide())
    assert row["next_action"] == "begin_attempt" and "on branch work." in next(iter(at.world.assignments.values()))["reason"]


def other_task_links_it(at):
    at.elsewhere(branch="other-task")


@pytest.mark.parametrize("arrange,change,action,words", [
    (only_the_other, other_task_links_it, "reconcile_pull_request", "task 77"),
    (only_the_other, lambda at: at.world.edit(41, external_links=[at.world.linked("branch", branch="work")]), "refresh_assessment", ""),
    (lambda at: (at.link("work"), at.publish("work", None)), lambda at: at.world.pull(7, "work", at.commit), "authorize_recovery",
     "It differs in pull_request"),
    (lambda at: (at.link("work"), at.publish("work", None, at=at.before)), lambda at: at.world.publish("work", at.commit),
     "refresh_selection", ""),
], ids=["another task", "a link", "a draft", "a push"])
def test_the_second_reading_asks_again_whose_branch_it_is(at, arrange, change, action, words):
    arrange(at)
    decision, reads = at.world.decide(), []

    def second(request, path):
        if path == "/agent/recovery" and request.method == "GET":
            reads.append(path)
            if len(reads) == 2:
                change(at)

    at.world.hooks.append(second)
    row = at.step(*decision)
    assert said(row) == (action, "pm") and words in row["blocker"] and at.world.writes == [] and len(reads) == 2
    if action == "refresh_selection":
        # Every value of the decision still fits, so the next pass uses it.
        assert said(at.step(*decision)) == ("begin_attempt", "worker")


@pytest.mark.parametrize("change", [{"authorized": False}, {"authorized": ...}, {"branch": "other-task"}], ids=["refused", "missing", "branch"])
def test_only_an_authorized_decision_prepares_the_assignment(at, change):
    world = at.world
    option, path = world.decide()
    first = path.read_text()
    real, world.write = world.write, None
    world.write = lambda task, name, body, request: (
        httpx.Response(503, json={}) if name == "routing-assessment" else real(task, name, body, request))
    assert said(at.step(option, path)) == ("retry_readback", "coordinator") and len(world.assignments) == 1
    world.write = real
    world.file(path.stem, {name: value for name, value in {**load_json(path), **change}.items() if value is not ...})
    row = at.step(option, path)
    assert said(row) == ("refresh_assessment", "pm") and row["decision"] == "changed" and world.writes == []
    path.write_text(first)
    row = at.step(option, path)
    assert said(row) == ("begin_attempt", "worker") and row["decision"] == "this" and world.kinds() == ["routing-assessment", "routing-preview"]
    assert len(world.assignments) == 1


@pytest.mark.parametrize("status,line,words", [
    (404, ("drop_decision", "pm"), "no task 4100"), (500, ("retry_readback", "coordinator"), "cannot be read")])
def test_a_decision_for_a_task_that_does_not_exist_is_dropped(at, status, line, words):
    packet = {**load_json(at.world.decide()[1]), "task_id": 4100}
    at.world.missing.add(4100)
    if status == 500:
        at.world.hooks.append(lambda request, path: httpx.Response(500, json={}) if path.startswith("/tasks/4100") else None)
    _, _, rows = at.world.run(*at.world.file("other", packet))
    assert said(rows[4100]) == line and words in rows[4100]["blocker"] and said(rows[41]) == PROPOSAL and at.world.writes == []


def test_a_refused_preview_is_sent_once_in_each_pass(at):
    world, answers = at.world, [409] * 5
    real, world.write = world.write, None

    def write(task, name, body, request):
        if name == "routing-preview" and answers:
            return httpx.Response(answers.pop(), json={"detail": {"code": "routing_preview_refused"}})
        return real(task, name, body, request)

    world.write = write
    decision, kinds = world.decide(), []
    for number in range(6):
        row = at.step(*decision)
        kinds += world.kinds()
        assert world.kinds().count("routing-preview") == 1
        if number < 5:
            assert said(row) == ("review_routing_preview", "pm") and "HTTP 409 (routing_preview_refused)" in row["blocker"]
            assert row["retry_when"] == "In the next pass, when the cause is gone"
            assert not any(event["title"] == "agent.routing.preview_recorded" for event in world.events[41])
    assert said(row) == ("begin_attempt", "worker")
    assert kinds.count("requeue") == kinds.count("routing-assessment") == 1


def test_links_of_another_repository_name_nothing(at):
    at.world.tasks[41]["external_links"].append({**at.world.linked("branch", branch="other-task"), "metadata_json": {
        "github_type": "branch", "repo_full_name": f"else/{REPO.split('/')[1]}", "branch": "other-task"}})
    only_the_other(at)
    assert "Only Git names other-task" in at.step()["branch_note"]
