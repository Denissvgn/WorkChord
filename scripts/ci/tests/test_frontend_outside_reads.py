"""Fail early when a frontend test reads a repository file outside frontend/ that CI does not carry.

The CI scratch copy holds frontend/ and the files in scripts/ci/shared_frontend_files.json only. A test
that resolves a path above frontend/ (``resolve(process.cwd(), '../config/x.json')`` or
``resolve(__dirname, '../../../config/x.json')``) passes on a developer machine and fails there unless the
file is on that list.
"""
import posixpath
import re
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parents[1]
sys.path.insert(0, str(SCRIPTS))
import run_disposable_checks as checks

SCANNED_FOLDERS = ('src', 'scripts')
SOURCE_SUFFIXES = {'.ts', '.tsx', '.js', '.jsx', '.mjs', '.cjs'}
# resolve(<base>, <literals...>) and join(<base>, <literals...>); the base names the folder the path starts from.
PATH_CALL = re.compile(r'\b(?:resolve|join)\(\s*(process\.cwd\(\)|__dirname)\s*,((?:[^()]|\([^()]*\))*)\)')
# new URL('<relative>', import.meta.url) resolves from the file's own folder.
URL_CALL = re.compile(r'new URL\(\s*([\'"`])((?:\\.|(?!\1).)*)\1\s*,\s*import\.meta\.url\s*\)')
LITERAL = re.compile(r'\'((?:\\.|[^\'\\])*)\'|"((?:\\.|[^"\\])*)"|`((?:\\.|[^`\\])*)`')


def outside_reads(frontend: Path) -> list[tuple[str, int, str]]:
    """Return (file, line, repository-relative path) for each path that leaves frontend/.

    A path with a dynamic part (a template placeholder) is reduced to the folder before that part and ends in '/*'.
    """
    found = []
    for folder in SCANNED_FOLDERS:
        for path in sorted((frontend / folder).rglob('*')):
            if path.suffix not in SOURCE_SUFFIXES or 'node_modules' in path.parts or not path.is_file():
                continue
            text = path.read_text()
            relative_dir = path.parent.relative_to(frontend).as_posix()
            requests = []
            for match in PATH_CALL.finditer(text):
                base = '.' if match.group(1) != '__dirname' else relative_dir
                parts = [next(group for group in literal.groups() if group is not None)
                         for literal in LITERAL.finditer(match.group(2))]
                requests.append((match.start(), base, parts))
            for match in URL_CALL.finditer(text):
                requests.append((match.start(), relative_dir, [match.group(2)]))
            for start, base, parts in requests:
                resolved = _resolve(base, parts)
                if resolved is not None:
                    found.append((path.relative_to(frontend).as_posix(), text.count('\n', 0, start) + 1, resolved))
    return found


def _resolve(base: str, parts: list[str]) -> str | None:
    segments, dynamic = [], False
    for part in parts:
        for segment in part.split('/'):
            if '${' in segment:
                dynamic = True
                break
            segments.append(segment)
        if dynamic:
            break
    joined = posixpath.normpath(posixpath.join(base, *segments)) if segments else base
    if joined != '..' and not joined.startswith('../'):
        return None  # stays inside frontend/
    # frontend/ is one level below the repository root, so '../x' is the repository path 'x'.
    repository_path = posixpath.normpath(joined[3:]) if joined != '..' else '.'
    return repository_path + ('/*' if dynamic else '')


def unshared(reads, shared) -> list[tuple[str, int, str]]:
    folders = tuple(entry.rsplit('/', 1)[0] + '/' for entry in shared)
    missing = []
    for file, line, target in reads:
        if target.endswith('/*'):
            allowed = any(folder.startswith(target[:-1]) for folder in folders)
        else:
            allowed = target in shared
        if not allowed:
            missing.append((file, line, target))
    return missing


class FrontendOutsideReads(unittest.TestCase):
    def test_every_outside_read_is_on_the_shared_list(self):
        missing = unshared(outside_reads(REPO / 'frontend'), checks.SHARED_FRONTEND_FILES)
        self.assertEqual([], missing, 'Frontend tests read files outside frontend/ that the CI scratch copy does not carry. '
                         'Add each file to scripts/ci/shared_frontend_files.json (see docs/local-development.md).')

    def test_the_existing_outside_reads_are_found(self):
        reads = {target for _, _, target in outside_reads(REPO / 'frontend')}
        self.assertTrue({'config/workflow-vocabulary.json', 'config/role-profile-assignment-modes.json',
                         'config/agent-team-manifest-codes.json', 'backend/app/services/template_service.py'} <= reads)
        self.assertIn('backend/tests/fixtures/*', reads)

    def test_every_shared_file_exists(self):
        for entry in checks.SHARED_FRONTEND_FILES:
            self.assertTrue((REPO / entry).is_file(), entry)

    def test_a_new_unshared_read_fails_the_guard(self):
        with tempfile.TemporaryDirectory() as directory:
            frontend = Path(directory)
            (frontend / 'src/feature').mkdir(parents=True)
            (frontend / 'scripts').mkdir()
            (frontend / 'src/feature/new.test.ts').write_text(
                "const a = readFileSync(resolve(process.cwd(), '../docs/new-guide.md'), 'utf8');\n"
                "const b = readFileSync(resolve(__dirname, '../../../config/other.json'), 'utf8');\n"
                "const c = readFileSync(resolve(process.cwd(), 'src/App.tsx'), 'utf8');\n"
                "const d = readFileSync(resolve(__dirname, '../../styles/x.css'), 'utf8');\n"
                "const e = readFileSync(resolve(process.cwd(), '../config', `${name}.json`), 'utf8');\n")
            reads = outside_reads(frontend)
            self.assertEqual([('src/feature/new.test.ts', 1, 'docs/new-guide.md'),
                              ('src/feature/new.test.ts', 2, 'config/other.json'),
                              ('src/feature/new.test.ts', 5, 'config/*')], reads)
            shared = ('config/workflow-vocabulary.json',)
            self.assertEqual([('src/feature/new.test.ts', 1, 'docs/new-guide.md'),
                              ('src/feature/new.test.ts', 2, 'config/other.json')], unshared(reads, shared))
            self.assertEqual([], unshared(reads, (*shared, 'docs/new-guide.md', 'config/other.json')))


if __name__ == '__main__':
    unittest.main()
