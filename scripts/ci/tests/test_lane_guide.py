"""The shell blocks of the guide to several lanes on one machine remove only the lane that the shell set up.

The blocks are read from the documents and run in temporary repositories by bash, and by zsh where it is installed.
``rm`` and ``npm`` are replaced by functions that print, and ``docker`` by one that keeps no containers.
"""
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = Path(__file__).resolve().parents[3]
SHELLS = {"bash": ["bash", "--noprofile", "--norc"], "zsh": ["zsh", "-f"]}
INSTALLED = [shell for shell, command in SHELLS.items() if shutil.which(command[0])]
STAND_INS = r"""
rm() { echo "RM $*"; }
npm() { echo "npm $*"; }
docker() {
    case $1 in
        run)
            while [ "$1" != --name ]; do shift; done
            case " $TAKEN " in *" $2 "*) echo "the name $2 is taken" >&2; return 125 ;; esac
            echo "id-of-$2" ;;
        stop) [ -n "$2" ] || { echo "no container named" >&2; return 1; }; echo "STOP $2" ;;
    esac
}
"""
REFUSED = "Nothing removed: LANE_HOME holds no record"


def blocks(document: str, heading: str) -> list[str]:
    """The bash blocks of the section under ``heading``."""
    text = (ROOT / document).read_text(encoding="utf-8")
    level = heading.index(" ")
    section = re.split(rf"^#{{1,{level}}} ", text.split(f"\n{heading}\n", 1)[1], flags=re.MULTILINE)[0]
    return [textwrap.dedent(match.group(2))
            for match in re.finditer(r"^( *)```bash\n(.*?)^\1```$", section, flags=re.MULTILINE | re.DOTALL)]


def block(document: str, heading: str, containing: str) -> str:
    found, = [text for text in blocks(document, heading) if containing in text]
    return found


GUIDE, CHECKS = "docs/local-development.md", "backend/tests/README.md"


class Machine:
    """A primary checkout with an origin, in a folder whose path has a space."""

    def __init__(self, folder: Path, shell: str) -> None:
        self.shell = shell
        self.base = folder / "one machine"
        self.primary = self.base / "primary"
        self.lanes = self.base / "lanes"
        for path in (self.base / "tmp", self.lanes):
            path.mkdir(parents=True)
        self.environment = {
            "PATH": os.environ["PATH"], "HOME": str(self.base), "TMPDIR": str(self.base / "tmp"),
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
        }
        origin = self.base / "origin.git"
        self.git("init", "--bare", "--initial-branch=main", str(origin), cwd=self.base)
        self.git("clone", str(origin), str(self.primary), cwd=self.base)
        (self.primary / ".gitignore").write_text(".env\n*.db\n.venv/\n")
        self.git("add", ".gitignore")
        self.git("commit", "-m", "first")
        self.git("push", "origin", "HEAD:main")
        python = self.primary / ".venv" / "bin" / "python"
        python.parent.mkdir(parents=True)
        python.symlink_to(sys.executable)

    def git(self, *arguments: str, cwd: Path | None = None) -> str:
        return subprocess.run(["git", *arguments], cwd=cwd or self.primary, env=self.environment, check=True,
                              capture_output=True, text=True).stdout

    def run(self, *parts: str, **environment: str) -> str:
        """Run the parts in one new shell in the primary checkout and return what it wrote."""
        script = self.base / "script.sh"
        script.write_text(STAND_INS + "\n".join(parts) + "\n")
        result = subprocess.run([*SHELLS[self.shell], str(script)], cwd=self.primary, timeout=60,
                                env={**self.environment, **environment}, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        return result.stdout

    def set_up(self, name: str, tree: Path | None = None) -> str:
        """The two set-up blocks, with the reader's own name and folder."""
        proposal, setup = blocks(GUIDE, "### Set up a lane")[:2]
        for old, new in (("NEW_LANE=lane-a", f"NEW_LANE={name}"),
                         ('"/path/to/worktrees/$NEW_LANE"', f'"{tree or self.lanes / name}"')):
            assert proposal.count(old) == 1, old
            proposal = proposal.replace(old, new)
        return proposal + setup

    def lane(self, name: str) -> Path:
        """Set up a lane and return its ``lane.env``."""
        output = self.run(self.set_up(name))
        records = list((self.base / "tmp").glob(f"workchord-lane-{name}.*/lane.env"))
        assert len(records) == 1, output
        return records[0]

    def lanes_left(self) -> set[str]:
        return {path.name for path in self.lanes.iterdir() if (path / ".git").is_file()}

    def branches(self) -> set[str]:
        return set(self.git("branch", "--format=%(refname:short)").split())


def clean_up() -> str:
    return block(GUIDE, "### Clean up a lane", "worktree remove")


def use(record: Path) -> str:
    return f'source "{record}"'


@contextmanager
def fresh_machine(shell: str):
    with tempfile.TemporaryDirectory() as folder:
        yield Machine(Path(folder), shell)


@unittest.skipUnless(INSTALLED, "needs bash or zsh")
class LaneGuideTests(unittest.TestCase):
    def assert_nothing_removed(self, machine: Machine, output: str, lanes: set[str]) -> None:
        self.assertIn(REFUSED, output)
        self.assertNotIn("RM ", output)
        self.assertEqual(machine.lanes_left(), lanes, output)
        self.assertEqual(machine.branches(), lanes | {"main"}, output)

    def test_a_lane_is_removed_from_the_shell_that_set_it_up(self):
        for shell in INSTALLED:
            with self.subTest(shell=shell), fresh_machine(shell) as machine:
                output = machine.run(machine.set_up("lane-a"), clean_up())
                self.assertIn("RM -rf ", output)
                self.assertEqual((machine.lanes_left(), machine.branches()), (set(), {"main"}), output)

    def test_a_lane_is_removed_from_a_new_terminal_with_the_printed_line(self):
        for shell in INSTALLED:
            with self.subTest(shell=shell), fresh_machine(shell) as machine:
                output = machine.run(machine.set_up("lane-a"))
                line = re.search(r"^In another terminal: (.*)$", output, flags=re.MULTILINE).group(1)
                (machine.lanes / "lane-a" / ".env").write_text("ignored\n")
                listed = machine.run(line, block(GUIDE, "### Clean up a lane", "--ignored"))
                # Before any port is taken, the lane's settings load without an error.
                self.assertEqual(listed, "!! .env\n")
                removed = machine.run(line, clean_up())
                self.assertIn(f"RM -rf {machine.base / 'tmp'}/workchord-lane-lane-a.", removed)
                self.assertEqual((machine.lanes_left(), machine.branches()), (set(), {"main"}), removed)

    def test_a_refused_set_up_leaves_nothing_to_clean_up(self):
        for shell in INSTALLED:
            with self.subTest(shell=shell), fresh_machine(shell) as machine:
                other = machine.lane("lane-b")
                machine.lane("lane-a")
                (machine.lanes / "plain-folder").mkdir()
                (machine.lanes / "plain-folder" / "file").touch()
                refusals = {
                    "folder of another lane": machine.set_up("lane-a"),
                    "branch of another lane": machine.set_up("lane-a", machine.lanes / "elsewhere"),
                    "folder that is no lane": machine.set_up("lane-c", machine.lanes / "plain-folder"),
                }
                for case, refused in refusals.items():
                    with self.subTest(case=case):
                        # The shell had another lane's settings before it tried.
                        output = machine.run(use(other), refused, 'echo "[$LANE$LANE_TREE$LANE_HOME]"', clean_up())
                        self.assertIn("[]", output)
                        self.assert_nothing_removed(machine, output, {"lane-a", "lane-b"})

    def test_unset_empty_and_mixed_up_settings_remove_nothing(self):
        for shell in INSTALLED:
            with self.subTest(shell=shell), fresh_machine(shell) as machine:
                own, other = machine.lane("lane-a"), machine.lane("lane-b")
                tree, home = machine.lanes / "lane-a", own.parent
                settings = {
                    "a new terminal": "",
                    "empty": "MAIN= LANE= LANE_TREE= LANE_HOME=",
                    "only a left-over folder": f'LANE_HOME="{other.parent}"',
                    "another lane's folder": f'{use(own)}; LANE_HOME="{other.parent}"',
                    "another lane's name": f"{use(own)}; LANE=lane-b",
                    "another worktree": f'{use(own)}; LANE_TREE="{tree.parent}/lane-b"',
                    "name and worktree without a folder": f'LANE=lane-a LANE_TREE="{tree}"',
                    "folder without a name": f'LANE_HOME="{home}" LANE_TREE="{tree}"',
                }
                for case, left in settings.items():
                    with self.subTest(case=case):
                        output = machine.run(left, clean_up())
                        self.assert_nothing_removed(machine, output, {"lane-a", "lane-b"})

    def test_git_keeps_a_worktree_with_untracked_work(self):
        for shell in INSTALLED:
            with self.subTest(shell=shell), fresh_machine(shell) as machine:
                record = machine.lane("lane-a")
                (machine.lanes / "lane-a" / "notes.txt").write_text("not committed\n")
                output = machine.run(use(record), clean_up())
                self.assertIn("contains modified or untracked files", output)
                self.assertNotIn("RM ", output)
                self.assertEqual(machine.lanes_left(), {"lane-a"})

    def test_the_port_lookup_leaves_out_the_reserved_ports(self):
        lookup = block(GUIDE, "### Set up a lane", "API_PORT")
        for shell in INSTALLED:
            with self.subTest(shell=shell), fresh_machine(shell) as machine:
                record = machine.lane("lane-a")
                (machine.base / "socket.py").write_text(
                    "ports = iter([49001, 49002, 49003, 49004])\n"
                    "class socket:\n"
                    "    def bind(self, address):\n"
                    "        self.port = next(ports)\n"
                    "    def getsockname(self):\n"
                    "        return '127.0.0.1', self.port\n"
                )
                output = machine.run(use(record), lookup, PYTHONPATH=str(machine.base),
                                     WORKCHORD_RESERVED_PORTS="49001, 49003")
                self.assertIn("API 49002, frontend 49004", output)
                output = machine.run(use(record), lookup, PYTHONPATH=str(machine.base), WORKCHORD_RESERVED_PORTS="web")
                self.assertIn("ValueError", output)
                self.assertNotIn("API 4900", output)

    def test_the_checks_keep_the_id_of_their_own_container(self):
        start = block(CHECKS, "## Before you push", "docker run")
        stop = block(CHECKS, "## Before you push", "docker stop")
        held = 'echo "[$CHECKS_PG]"'
        for shell in INSTALLED:
            with self.subTest(shell=shell), fresh_machine(shell) as machine:
                output = machine.run("LANE=lane-a", start, held, stop, held, TAKEN="lane-a-checks-pg")
                self.assertEqual(output.count("[]"), 2, output)
                self.assertNotIn("STOP ", output)
                output = machine.run("LANE=lane-a", start, "CHECKS_PG_NAME=lane-a-checks-pg-2", start, held,
                                     'echo "lane=$LANE"', stop, held, TAKEN="lane-a-checks-pg")
                self.assertIn("[id-of-lane-a-checks-pg-2]", output)
                self.assertIn("lane=lane-a", output)
                self.assertIn("STOP id-of-lane-a-checks-pg-2", output)
                self.assertIn("[]", output)
                output = machine.run(start, "CHECKS_PG_NAME=second", start, held, stop, start, held)
                self.assertIn("already holds the container id-of-workchord-checks-pg", output)
                self.assertIn("[id-of-workchord-checks-pg]", output)
                self.assertIn("STOP id-of-workchord-checks-pg", output)
                self.assertTrue(output.rstrip().endswith("[id-of-second]"), output)


if __name__ == "__main__":
    unittest.main()
