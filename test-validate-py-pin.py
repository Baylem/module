"""Regression tests for `validate.py --pin`.

A moved digest must come with a patch version bump in both module.yaml and
spec.version, because installs only pick up a changed template when the version
changes. No network is needed: the registry lookup is replaced.
"""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import validate

OLD = "sha256:" + "a" * 64
NEW = "sha256:" + "b" * 64

MODULE_YAML = """\
# yaml-language-server: $schema=../.schema/module.schema.json
name: demo
version: 1.2.3 # keep in step with spec.version
gameplaneMinVersion: 0.2.0
"""

TEMPLATE_YAML = """\
# A comment that must survive.
metadata:
  name: demo
  version: 9.9.9
spec:
  # version: 7.7.7
  configSchema:
    properties:
      version: 8.8.8
  version: 1.2.3   # module version
  image: example/game:1@{digest}
  versions:
    - id: stable
      version: 6.6.6
      image: example/game:1@{digest}
    - id: preview
      image: example/game:preview # gameplane:floating
"""


def _resolver(digests):
    """A resolve_digest stand-in: ref -> digest; an unknown ref fails."""

    def resolve(ref):
        if ref in digests:
            return {"ok": True, "digest": digests[ref]}
        return {"ok": False, "skipped": False, "network_error": True, "reason": "unreachable"}

    return resolve


def _write_module(root, name, module_yaml, template_yaml):
    module_dir = Path(root) / name
    module_dir.mkdir()
    (module_dir / "module.yaml").write_bytes(module_yaml.encode("utf-8"))
    (module_dir / "template.yaml").write_bytes(template_yaml.encode("utf-8"))
    return module_dir


def _read(module_dir, name):
    return (module_dir / name).read_bytes().decode("utf-8")


def _pin(module_dirs, digests):
    out = StringIO()
    with patch.object(validate, "resolve_digest", _resolver(digests)), redirect_stdout(out):
        code = validate.pin_templates(module_dirs)
    return code, out.getvalue()


class PinTest(unittest.TestCase):
    def test_moved_digest_bumps_patch_in_both_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            module_dir = _write_module(tmp, "demo", MODULE_YAML, TEMPLATE_YAML.format(digest=OLD))
            code, out = _pin([module_dir], {"example/game:1": NEW})
            module_yaml = _read(module_dir, "module.yaml")
            template_yaml = _read(module_dir, "template.yaml")
        self.assertEqual(code, 0)
        self.assertEqual(module_yaml, MODULE_YAML.replace("version: 1.2.3 #", "version: 1.2.4 #"))
        # Byte-identical apart from the two digests and spec.version: nested
        # version keys, spec.versions entries and the floating line stay.
        expected = TEMPLATE_YAML.format(digest=NEW).replace(
            "\n  version: 1.2.3   #", "\n  version: 1.2.4   #"
        )
        self.assertEqual(template_yaml, expected)
        self.assertIn("version 1.2.3 -> 1.2.4", out)
        self.assertIn("1 module version(s) bumped", out)

    def test_unmoved_digest_changes_nothing(self):
        template = TEMPLATE_YAML.format(digest=OLD)
        with tempfile.TemporaryDirectory() as tmp:
            module_dir = _write_module(tmp, "demo", MODULE_YAML, template)
            code, out = _pin([module_dir], {"example/game:1": OLD})
            self.assertEqual(_read(module_dir, "module.yaml"), MODULE_YAML)
            self.assertEqual(_read(module_dir, "template.yaml"), template)
        self.assertEqual(code, 0)
        self.assertIn("0 module version(s) bumped", out)

    def test_floating_line_alone_does_not_bump(self):
        template = "spec:\n  version: 1.2.3\n  image: example/game:preview # gameplane:floating\n"
        with tempfile.TemporaryDirectory() as tmp:
            module_dir = _write_module(tmp, "demo", MODULE_YAML, template)
            code, _ = _pin([module_dir], {"example/game:preview": NEW})
            self.assertEqual(_read(module_dir, "module.yaml"), MODULE_YAML)
            self.assertEqual(_read(module_dir, "template.yaml"), template)
        self.assertEqual(code, 0)

    def test_version_mismatch_writes_nothing_for_that_module_only(self):
        mismatched = MODULE_YAML.replace("version: 1.2.3 #", "version: 1.3.0 #")
        template = TEMPLATE_YAML.format(digest=OLD)
        with tempfile.TemporaryDirectory() as tmp:
            bad = _write_module(tmp, "bad", mismatched, template)
            good = _write_module(tmp, "good", MODULE_YAML, template)
            code, out = _pin([bad, good], {"example/game:1": NEW})
            self.assertEqual(_read(bad, "module.yaml"), mismatched)
            self.assertEqual(_read(bad, "template.yaml"), template)
            self.assertIn("version: 1.2.4 #", _read(good, "module.yaml"))
            self.assertIn(NEW, _read(good, "template.yaml"))
        self.assertEqual(code, 1)
        self.assertIn("bad: module.yaml version 1.3.0", out)
        self.assertIn("1 module version(s) bumped", out)

    def test_unbumpable_versions_write_nothing(self):
        template = TEMPLATE_YAML.format(digest=OLD)
        cases = {
            "not plain X.Y.Z": (
                MODULE_YAML.replace("version: 1.2.3 #", "version: 1.2.3-rc.1 #"),
                template,
            ),
            "no module version": ("name: demo\n", template),
            "no spec.version": (MODULE_YAML, template.replace("\n  version: 1.2.3   #", "\n  #")),
        }
        for label, (module_yaml, template_yaml) in cases.items():
            with self.subTest(label), tempfile.TemporaryDirectory() as tmp:
                module_dir = _write_module(tmp, "demo", module_yaml, template_yaml)
                code, _ = _pin([module_dir], {"example/game:1": NEW})
                self.assertEqual(code, 1)
                self.assertEqual(_read(module_dir, "module.yaml"), module_yaml)
                self.assertEqual(_read(module_dir, "template.yaml"), template_yaml)

    def test_missing_module_yaml_writes_nothing(self):
        template = TEMPLATE_YAML.format(digest=OLD)
        with tempfile.TemporaryDirectory() as tmp:
            module_dir = _write_module(tmp, "demo", MODULE_YAML, template)
            (module_dir / "module.yaml").unlink()
            code, _ = _pin([module_dir], {"example/game:1": NEW})
            self.assertEqual(_read(module_dir, "template.yaml"), template)
            self.assertFalse((module_dir / "module.yaml").exists())
        self.assertEqual(code, 1)

    def test_partly_resolved_module_is_pinned_bumped_and_reported(self):
        # The refs that resolved moved, so installs must pick them up; the one
        # that did not stays as it was and still fails the run.
        template = (
            "spec:\n  version: 1.2.3\n"
            f"  image: example/game:1@{OLD}\n"
            "  versions:\n"
            f"    - image: example/other:2@{OLD}\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            module_dir = _write_module(tmp, "demo", MODULE_YAML, template)
            code, out = _pin([module_dir], {"example/game:1": NEW})
            template_yaml = _read(module_dir, "template.yaml")
            self.assertIn("version: 1.2.4 #", _read(module_dir, "module.yaml"))
        self.assertEqual(code, 1)
        self.assertIn("version: 1.2.4\n", template_yaml)
        self.assertIn(f"example/game:1@{NEW}", template_yaml)
        self.assertIn(f"example/other:2@{OLD}", template_yaml)
        self.assertIn("example/other:2", out)

    def test_flow_mapping_images_are_pinned(self):
        # customVersion lists its images as one-line flow mappings.
        template = (
            "spec:\n  version: 1.2.3\n"
            "  customVersion:\n"
            "    images:\n"
            '      - {{ below: "1.17", image: example/game:1@{digest} }}\n'
            "      - {{ image: example/game:1@{digest}, below: '26' }} # kept\n"
            "    snapshotImages:\n"
            "      - {{image: example/game:1@{digest}}}\n"
            "      - {{ image: example/game:preview }} # gameplane:floating\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            module_dir = _write_module(tmp, "demo", MODULE_YAML, template.format(digest=OLD))
            code, _ = _pin([module_dir], {"example/game:1": NEW})
            template_yaml = _read(module_dir, "template.yaml")
            self.assertIn("version: 1.2.4 #", _read(module_dir, "module.yaml"))
        self.assertEqual(code, 0)
        self.assertEqual(
            template_yaml,
            template.format(digest=NEW).replace("version: 1.2.3", "version: 1.2.4"),
        )

    def test_quotes_and_line_endings_are_kept(self):
        module_yaml = 'name: demo\r\nversion: "1.2.9"\r\n'
        template = f"spec:\r\n  version: '1.2.9'\r\n  image: example/game:1@{OLD}\r\n"
        with tempfile.TemporaryDirectory() as tmp:
            module_dir = _write_module(tmp, "demo", module_yaml, template)
            code, _ = _pin([module_dir], {"example/game:1": NEW})
            self.assertEqual(_read(module_dir, "module.yaml"), 'name: demo\r\nversion: "1.2.10"\r\n')
            self.assertEqual(
                _read(module_dir, "template.yaml"),
                f"spec:\r\n  version: '1.2.10'\r\n  image: example/game:1@{NEW}\r\n",
            )
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
