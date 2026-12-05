"""Regression tests for the bounded, offline README link check."""

import tempfile
import unittest
from pathlib import Path

from tools.check_readme_links import missing_relative_links


class ReadmeLinksTests(unittest.TestCase):
    def test_existing_relative_target_and_missing_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "a b.md").write_text("content", encoding="utf-8")
            readme = root / "README.md"
            readme.write_text(
                "[ok](docs/a%20b.md#part)\n[bad](docs/missing.md)\n",
                encoding="utf-8",
            )
            self.assertEqual(missing_relative_links(readme), ["docs/missing.md"])

    def test_skips_external_anchor_root_absolute_and_code_fences(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            readme = Path(tmp) / "README.md"
            readme.write_text(
                "[web](https://example.org/a) [mail](mailto:a@example.org) "
                "[anchor](#section) [root](/absolute)\n"
                "```markdown\n[example](missing.md)\n```\n"
                "~~~\n[example](also-missing.md)\n~~~\n",
                encoding="utf-8",
            )
            self.assertEqual(missing_relative_links(readme), [])

    def test_reports_missing_file_after_closing_fence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            readme = Path(tmp) / "README.md"
            readme.write_text("```\n[x](ignored)\n```\n[x](missing)\n", encoding="utf-8")
            self.assertEqual(missing_relative_links(readme), ["missing"])


if __name__ == "__main__":
    unittest.main()
