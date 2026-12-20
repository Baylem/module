"""Regression tests for validate.py checks that must never be skipped silently.

- a gp-module run that produces no JSON report is an error, not "no findings";
- an unparseable module.yaml is an error, not a skipped version check;
- every official module folder is under the directory-layout rule.

No network and no gp-module build are needed: gp-module is stood in for by
small shell scripts.
"""

from pathlib import Path
import os
import stat
import tempfile
import unittest

import validate

ROOT = Path(__file__).resolve().parent


def _script(directory: Path, body: str) -> str:
    path = directory / "fake-gp-module"
    path.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return str(path)


class OfflineValidateTest(unittest.TestCase):
    def test_no_json_report_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            gp_bin = _script(Path(tmp), "echo 'panic: boom' >&2; exit 2")
            findings, err = validate.run_offline_validate(gp_bin, [Path(tmp)])
        self.assertEqual(findings, {})
        self.assertIsNotNone(err)
        self.assertIn("panic: boom", err)

    def test_findings_are_mapped_per_module_despite_nonzero_exit(self):
        report = (
            '{"modules": [{"name": "demo", "findings": [{"level": "ERROR", '
            '"ruleId": "duplicate-port-collision", "file": "template.yaml", '
            '"line": 7, "message": "duplicate port"}]}]}'
        )
        with tempfile.TemporaryDirectory() as tmp:
            gp_bin = _script(Path(tmp), f"echo '{report}'; exit 1")
            findings, err = validate.run_offline_validate(gp_bin, [Path(tmp)])
        self.assertIsNone(err)
        self.assertEqual(len(findings["demo"]), 1)
        finding = findings["demo"][0]
        self.assertEqual(finding.level, validate.ERROR)
        self.assertEqual(finding.rule, "duplicate-port-collision")
        self.assertEqual(finding.message, "template.yaml:7: duplicate port")

    def test_missing_binary_is_an_error(self):
        findings, err = validate.run_offline_validate(os.devnull + "-missing", [])
        self.assertEqual(findings, {})
        self.assertIsNotNone(err)


class ModuleYamlTest(unittest.TestCase):
    def test_unparseable_module_yaml_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            module_dir = Path(tmp)
            (module_dir / "module.yaml").write_text("version: [1.0.0\n", encoding="utf-8")
            spec = {"version": "1.0.0", "image": "example/game:1@sha256:" + "0" * 64}
            # Template-only rules: an unreachable image cache entry keeps this offline.
            cache = {spec["image"]: {"ok": False, "skipped": True, "network_error": False, "reason": "offline"}}
            findings = validate.validate_module(spec, cache, module_dir)
        self.assertIn("module-yaml-unparseable", [f.rule for f in findings])
        self.assertTrue(any(f.level == validate.ERROR for f in findings if f.rule == "module-yaml-unparseable"))


class LayoutCoverageTest(unittest.TestCase):
    def test_every_official_module_is_layout_enforced(self):
        modules = sorted(
            d.name for d in ROOT.iterdir() if d.is_dir() and (d / "template.yaml").is_file()
        )
        self.assertTrue(modules)
        missing = [m for m in modules if m not in validate.LAYOUT_ENFORCED_MODULES]
        self.assertEqual(missing, [], "add these modules to LAYOUT_ENFORCED_MODULES")


if __name__ == "__main__":
    unittest.main()
