import unittest
from datetime import datetime, timezone

from github_ai_repo_radar.verification import (
    _days_since,
    _license_posture,
    score_verified_repository,
    verification_tier,
    verify_repository,
)


class FakeRepositoryClient:
    def get_json(self, path, params=None, allow_not_found=False):
        if path.endswith("/contents"):
            return [{"name": "README.md"}, {"name": "tests"}]
        if path.endswith("/actions/runs"):
            return {"workflow_runs": [{"conclusion": "success", "html_url": "https://example.test/ci"}]}
        if path.endswith("/releases/latest"):
            return {"tag_name": "v1.2.0"}
        raise AssertionError(path)


def candidate():
    return {
        "full_name": "owner/repo",
        "pushed_at": "2026-07-20T00:00:00Z",
        "matched_searches": ["a", "b"],
        "direct_relevance_score": 5,
        "license": "MIT",
        "stars": 250,
        "forks": 30,
        "open_issues": 4,
        "homepage": "",
    }


class VerificationTests(unittest.TestCase):
    def test_license_postures_are_conservative(self):
        self.assertEqual(_license_posture("MIT"), "permissive")
        self.assertEqual(_license_posture("GPL-3.0"), "copyleft_review_required")
        self.assertEqual(_license_posture(""), "unknown_do_not_copy")

    def test_days_since_is_deterministic_with_supplied_clock(self):
        now = datetime(2026, 7, 27, tzinfo=timezone.utc)
        self.assertEqual(_days_since("2026-07-20T00:00:00Z", now), 7)

    def test_tier_requires_operational_evidence(self):
        self.assertEqual(verification_tier({}), "metadata_only")
        self.assertEqual(verification_tier({"has_release": True}), "substantiated_public_evidence")
        self.assertEqual(
            verification_tier({"has_ci": True, "has_tests": True, "latest_ci_conclusion": "success"}),
            "strong_public_evidence",
        )

    def test_verification_collects_read_only_signals(self):
        row = verify_repository(FakeRepositoryClient(), candidate(), check_homepage=False)
        self.assertTrue(row["has_readme"])
        self.assertTrue(row["has_tests"])
        self.assertEqual(row["latest_ci_conclusion"], "success")
        self.assertEqual(row["verification_tier"], "strong_public_evidence")
        self.assertIn("not executed", row["verification_scope"])

    def test_score_flags_unclear_license(self):
        row = candidate() | {
            "license": "",
            "license_posture": "unknown_do_not_copy",
            "has_readme": True,
            "has_tests": False,
            "has_ci": False,
            "has_release": True,
            "homepage_reachable": False,
            "latest_ci_conclusion": None,
        }
        score, _, risks = score_verified_repository(row)
        self.assertGreater(score, 0)
        self.assertTrue(any("do not copy" in risk for risk in risks))


if __name__ == "__main__":
    unittest.main()
