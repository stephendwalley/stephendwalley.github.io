import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.preprocess import (
    PreprocessError,
    has_pandoc_citations,
    preprocess,
    render_with_pandoc,
    split_front_matter,
)


class FrontMatterTests(unittest.TestCase):
    def test_splits_yaml_front_matter(self):
        front_matter, body = split_front_matter("---\ntitle: Test\n---\n\nBody\n")
        self.assertEqual(front_matter, "---\ntitle: Test\n---\n")
        self.assertEqual(body, "\nBody\n")

    def test_rejects_missing_front_matter(self):
        with self.assertRaisesRegex(PreprocessError, "must start"):
            split_front_matter("Body only")

    def test_detects_pandoc_citations(self):
        self.assertTrue(has_pandoc_citations("Prior work [@example]."))
        self.assertTrue(has_pandoc_citations("Prior work [-@example]."))
        self.assertFalse(has_pandoc_citations("A normal [link](https://example.com)."))


class PreprocessTests(unittest.TestCase):
    @patch("scripts.preprocess.subprocess.run")
    def test_enables_backslash_math_delimiters(self, run):
        run.return_value.stdout = "<span class=\"math inline\">\\(x\\)</span>\n"
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = root / "index.md"
            bibliography = root / "references.bib"
            source.write_text("---\ntitle: Math\n---\n\n\\(x\\)\n", encoding="utf-8")
            bibliography.write_text("", encoding="utf-8")

            rendered = render_with_pandoc(source, bibliography, "pandoc")

        command = run.call_args.args[0]
        self.assertTrue(
            any("tex_math_single_backslash+tex_math_double_backslash" in item for item in command)
        )
        self.assertIn("math inline", rendered)

    def test_copies_plain_markdown_and_assets(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = root / "content"
            output = root / "output"
            bundle = source / "posts" / "plain"
            bundle.mkdir(parents=True)
            (bundle / "index.md").write_text(
                "---\ntitle: Plain\n---\n\nNo citations.\n", encoding="utf-8"
            )
            (bundle / "figure.svg").write_text("<svg/>", encoding="utf-8")

            rendered = preprocess(source, output, "pandoc")

            self.assertEqual(rendered, 0)
            self.assertTrue((output / "posts" / "plain" / "figure.svg").is_file())
            self.assertIn(
                "No citations.",
                (output / "posts" / "plain" / "index.md").read_text(encoding="utf-8"),
            )

    def test_rejects_citations_without_bibliography(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = root / "content"
            output = root / "output"
            source.mkdir()
            (source / "index.md").write_text(
                "---\ntitle: Broken\n---\n\nClaim [@missing].\n", encoding="utf-8"
            )

            with self.assertRaisesRegex(PreprocessError, "no references.bib"):
                preprocess(source, output, "pandoc")

    @patch("scripts.preprocess.render_with_pandoc")
    def test_renders_bundle_with_bibliography(self, render_with_pandoc):
        render_with_pandoc.return_value = "---\ntitle: Rendered\n---\n<p>Rendered</p>\n"
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = root / "content"
            output = root / "output"
            bundle = source / "posts" / "cited"
            bundle.mkdir(parents=True)
            (bundle / "index.md").write_text(
                "---\ntitle: Cited\n---\n\nClaim [@paper].\n", encoding="utf-8"
            )
            (bundle / "references.bib").write_text(
                "@article{paper, title={Paper}}\n", encoding="utf-8"
            )

            rendered = preprocess(source, output, "pandoc")

            self.assertEqual(rendered, 1)
            self.assertIn(
                "<p>Rendered</p>",
                (output / "posts" / "cited" / "index.md").read_text(encoding="utf-8"),
            )


if __name__ == "__main__":
    unittest.main()
