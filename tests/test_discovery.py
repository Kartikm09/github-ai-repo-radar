import json
import tempfile
import unittest
from pathlib import Path

from github_ai_repo_radar.discovery import _theme_relevance, discover_repositories, load_search_specs


def repo_item(name="owner/agent-lab", stars=180, *, fork=False, archived=False):
    owner, short_name = name.split("/", 1)
    return {
        "full_name": name,
        "name": short_name,
        "owner": {"login": owner},
        "html_url": f"https://github.com/{name}",
        "description": "Agent evaluation and tool calling laboratory",
        "homepage": "",
        "stargazers_count": stars,
        "forks_count": 20,
        "open_issues_count": 3,
        "language": "Python",
        "license": {"spdx_id": "MIT"},
        "topics": ["ai-agents", "evaluation"],
        "default_branch": "main",
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-07-20T00:00:00Z",
        "pushed_at": "2026-07-20T00:00:00Z",
        "archived": archived,
        "fork": fork,
    }


class FakeSearchClient:
    def __init__(self, items):
        self.items = items

    def get_json(self, path, params=None):
        self.last_path = path
        self.last_params = params
        return {"items": self.items}


class DiscoveryTests(unittest.TestCase):
    def test_query_catalogue_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "queries.json"
            path.write_text(json.dumps([{"id": "mcp", "theme": "agent-engineering", "query": "mcp"}]))
            self.assertEqual(load_search_specs(path)[0]["id"], "mcp")

    def test_invalid_query_catalogue_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "queries.json"
            path.write_text("[]")
            with self.assertRaises(ValueError):
                load_search_specs(path)

    def test_discovery_filters_forks_archives_and_star_band(self):
        client = FakeSearchClient(
            [
                repo_item(),
                repo_item("owner/forked-agent", fork=True),
                repo_item("owner/archived-agent", archived=True),
                repo_item("owner/tiny-agent", stars=20),
            ]
        )
        rows = discover_repositories(
            client,
            [{"id": "agents", "theme": "agent-engineering", "query": "agent"}],
            min_stars=100,
            max_stars=500,
            pushed_since="2026-04-28",
        )
        self.assertEqual([row["full_name"] for row in rows], ["owner/agent-lab"])
        self.assertIn("stars:100..500", client.last_params["q"])

    def test_duplicate_search_results_merge_provenance(self):
        client = FakeSearchClient([repo_item()])
        rows = discover_repositories(
            client,
            [
                {"id": "agents", "theme": "agent-engineering", "query": "agent"},
                {"id": "evals", "theme": "evaluation-security", "query": "evaluation"},
            ],
            min_stars=100,
            max_stars=500,
            pushed_since="2026-04-28",
        )
        self.assertEqual(rows[0]["matched_searches"], ["agents", "evals"])
        self.assertEqual(set(rows[0]["matched_themes"]), {"agent-engineering", "evaluation-security"})

    def test_legal_matching_accepts_law_prefix_but_not_claw(self):
        law = {"name": "lawglance", "description": "Legal workspace", "topics": []}
        claw = {"name": "WildClawBench", "description": "Agent benchmark", "topics": []}
        self.assertGreaterEqual(_theme_relevance(law)["legal-ai"], 4)
        self.assertEqual(_theme_relevance(claw)["legal-ai"], 0)


if __name__ == "__main__":
    unittest.main()
