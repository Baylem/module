"""gp-module findings must not vanish when their name matches no module folder.

No network and no gp-module build are needed: gp-module is stood in for by a
small shell script.
"""

from pathlib import Path
import stat
import tempfile
import unittest

import validate


def _finding(message="broken"):
    return validate.Finding(validate.ERROR, "offline-rule", message)


class UnmatchedFindingsTest(unittest.TestCase):
    def test_unmatched_name_with_findings_is_returned(self):
        finding = _finding()
        unmatched = validate.unmatched_offline_findings({"other": [finding]}, {"demo"})
        self.assertEqual(unmatched, {"other": [finding]})

    def test_matched_names_and_empty_lists_are_not_returned(self):
        findings = {"demo": [_finding()], "other": [], None: []}
        self.assertEqual(validate.unmatched_offline_findings(findings, {"demo"}), {})

    def test_missing_name_is_returned(self):
        finding = _finding()
        unmatched = validate.unmatched_offline_findings({None: [finding]}, {"demo"})
        self.assertEqual(unmatched, {None: [finding]})

    def test_nameless_report_entries_do_not_overwrite_each_other(self):
        report = (
            '{"modules": [{"findings": [{"message": "first"}]}, '
            '{"findings": []}]}'
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fake-gp-module"
            path.write_text(f"#!/bin/sh\necho '{report}'; exit 1\n", encoding="utf-8")
            path.chmod(path.stat().st_mode | stat.S_IXUSR)
            findings, err = validate.run_offline_validate(str(path), [Path(tmp)])
        self.assertIsNone(err)
        self.assertEqual(len(findings[None]), 1)


if __name__ == "__main__":
    unittest.main()
