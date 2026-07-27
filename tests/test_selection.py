import unittest

from scripts.discover_repos import _build_verification_pool, _select_balanced


def evidence_row(name, score, theme="agent-engineering", tier="strong_public_evidence"):
    theme_scores = {
        "agent-engineering": 0,
        "evaluation-security": 0,
        "low-code-automation": 0,
        "legal-ai": 0,
    }
    theme_scores[theme] = 8
    return {
        "full_name": name,
        "stars": 200,
        "project_kind": "software",
        "verification_tier": tier,
        "evidence_score": score,
        "latest_ci_conclusion": "success" if tier == "strong_public_evidence" else None,
        "theme_relevance": theme_scores,
        "theme_search_counts": {theme: 2},
        "matched_searches": ["one", "two"],
        "matched_themes": [theme],
    }


class SelectionTests(unittest.TestCase):
    def test_metadata_only_rows_are_not_selected(self):
        rows = [evidence_row("owner/good", 70), evidence_row("owner/weak", 99, tier="metadata_only")]
        selected = _select_balanced(rows, 1)
        self.assertEqual(selected[0]["full_name"], "owner/good")

    def test_selected_rows_are_globally_ranked_by_evidence(self):
        rows = [
            evidence_row("owner/agent", 70, "agent-engineering"),
            evidence_row("owner/legal", 95, "legal-ai"),
        ]
        selected = _select_balanced(rows, 2)
        self.assertEqual([item["full_name"] for item in selected], ["owner/legal", "owner/agent"])

    def test_verification_pool_reserves_theme_candidates(self):
        rows = [
            evidence_row("owner/agent", 70, "agent-engineering"),
            evidence_row("owner/legal", 70, "legal-ai"),
            evidence_row("owner/security", 70, "evaluation-security"),
            evidence_row("owner/automation", 70, "low-code-automation"),
        ]
        selected = _build_verification_pool(rows, 4)
        self.assertEqual({item["full_name"] for item in selected}, {item["full_name"] for item in rows})


if __name__ == "__main__":
    unittest.main()
