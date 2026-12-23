"""The lane report warns early and never needs a complete test report."""

import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lane_report

JUNIT = """<testsuites><testsuite>
<testcase classname="tests.test_slow" name="a" time="90"/>
<testcase classname="tests.test_slow.TestGroup" name="b" time="30"/>
<testcase classname="tests.database.test_quick" name="c" time="6"/>
</testsuite></testsuites>"""


class LaneReport(unittest.TestCase):
    def report(self, seconds, *, junit=JUNIT, actions=True):
        with tempfile.TemporaryDirectory() as directory:
            path, summary = Path(directory) / 'sqlite.xml', Path(directory) / 'summary.md'
            if junit:
                path.write_text(junit)
            printed = io.StringIO()
            environ = {'GITHUB_ACTIONS': 'true', 'GITHUB_STEP_SUMMARY': str(summary)} if actions else {}
            with contextlib.redirect_stdout(printed):
                lane_report.report('sqlite, rest', path, seconds, 1000, environ=environ)
            return printed.getvalue(), summary.read_text() if summary.exists() else None

    def test_a_lane_warns_from_sixty_percent_of_its_limit(self):
        self.assertNotIn('::warning', self.report(599)[0])
        self.assertIn('::warning', self.report(600)[0])
        self.assertIn('WARNING: ', self.report(600, actions=False)[0])

    def test_the_summary_lists_the_slowest_files_first(self):
        _, summary = self.report(100)
        self.assertIn('10%', summary)
        self.assertIn('| `tests.test_slow` | 2 | 2.0 |', summary)
        self.assertLess(summary.index('tests.test_slow'), summary.index('tests.database.test_quick'))

    def test_a_lane_without_a_report_is_still_reported(self):
        for junit in (None, '<testsuites><test'):
            with self.subTest(junit=junit):
                printed, summary = self.report(1000, junit=junit)
                self.assertIn('::warning', printed)
                self.assertIn('No usable test report was written', summary)


if __name__ == '__main__':
    unittest.main()
