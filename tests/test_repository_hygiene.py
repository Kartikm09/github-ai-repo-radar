import re
import unittest
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


class RepositoryHygieneTests(unittest.TestCase):
    def test_local_markdown_links_resolve(self):
        broken = []
        for markdown in ROOT.rglob("*.md"):
            if any(part in {".git", ".venv"} for part in markdown.parts):
                continue
            for raw_target in MARKDOWN_LINK.findall(markdown.read_text(encoding="utf-8")):
                target = raw_target.strip().split(" ", 1)[0].strip("<>")
                if not target or target.startswith("#") or "://" in target or target.startswith("mailto:"):
                    continue
                path = unquote(target.split("#", 1)[0])
                if path and not (markdown.parent / path).resolve().exists():
                    broken.append(f"{markdown.relative_to(ROOT)} -> {target}")
        self.assertEqual(broken, [])

    def test_generated_dashboard_escapes_dynamic_html(self):
        javascript = (ROOT / "site" / "app.js").read_text(encoding="utf-8")
        self.assertIn("escapeHtml", javascript)
        self.assertNotIn("eval(", javascript)

    def test_environment_example_contains_no_token(self):
        value = (ROOT / ".env.example").read_text(encoding="utf-8")
        self.assertEqual(value.split("GITHUB_TOKEN=", 1)[1].strip(), "")


if __name__ == "__main__":
    unittest.main()
