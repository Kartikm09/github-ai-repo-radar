import unittest

from github_ai_repo_radar import score_repo, summarize_repos


class RepoRadarTests(unittest.TestCase):
    def test_missing_license_and_stale_activity_are_risky(self):
        report = score_repo({"name": "x", "pushed_at": "2025-01-01T00:00:00Z", "license": "", "open_issues": 200})
        self.assertIn("license unclear", report.risks)
        self.assertIn(report.decision, {"watch", "avoid_for_now"})

    def test_external_action_pushes_to_watch(self):
        report = score_repo({
            "name": "platform-agent",
            "stars": 50000,
            "forks": 4000,
            "open_issues": 20,
            "license": "MIT",
            "pushed_at": "2026-07-07T00:00:00Z",
            "has_docs": True,
            "workflow_fit": 12,
            "can_take_external_actions": True,
        })
        self.assertIn("approval gates required", " ".join(report.risks))

    def test_summary_counts_decisions(self):
        summary = summarize_repos([{"name": "a"}, {"name": "b", "license": "MIT", "pushed_at": "2026-07-07T00:00:00Z"}])
        self.assertEqual(summary["count"], 2)
        self.assertIn("watch", summary["decisions"])


if __name__ == "__main__":
    unittest.main()
