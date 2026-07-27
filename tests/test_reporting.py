import json
import tempfile
import unittest
from pathlib import Path

from github_ai_repo_radar.reporting import (
    build_outputs,
    clean_room_blueprint,
    render_selection_matrix,
    validate_snapshot,
)


def row(rank=1, name="owner/repo"):
    return {
        "rank": rank,
        "full_name": name,
        "url": f"https://github.com/{name}",
        "url_reachable": True,
        "description": "A legal contract evaluation agent",
        "stars": 200,
        "portfolio_theme": "legal-ai",
        "verification_tier": "substantiated_public_evidence",
        "license_posture": "unknown_do_not_copy",
        "license": "",
        "evidence_score": 70,
        "has_ci": False,
        "has_tests": True,
        "has_release": False,
        "homepage_reachable": False,
        "latest_ci_conclusion": None,
        "strengths": ["README present"],
        "risks": ["license missing"],
    }


class ReportingTests(unittest.TestCase):
    def test_snapshot_rejects_duplicate_and_out_of_band_entries(self):
        snapshot = {"repositories": [row(1), row(2)]}
        snapshot["repositories"][1]["stars"] = 700
        problems = validate_snapshot(snapshot)
        self.assertTrue(any("duplicate" in problem for problem in problems))
        self.assertTrue(any("outside" in problem for problem in problems))

    def test_clean_room_blueprint_blocks_unknown_license_copying(self):
        blueprint = clean_room_blueprint(row())
        self.assertIn("Do not copy", blueprint["boundary"])
        self.assertIn("legal advice", blueprint["adaptation"])

    def test_selection_matrix_names_three_distinct_projects(self):
        matrix = render_selection_matrix()
        self.assertIn("agent-skill-supply-chain-auditor", matrix)
        self.assertIn("legal-citation-verification-lab", matrix)

    def test_builder_writes_all_artifact_types(self):
        rows = [row(index, f"owner/repo-{index}") for index in range(1, 101)]
        snapshot = {
            "generated_at": "2026-07-27T00:00:00+00:00",
            "methodology": {"pushed_since": "2026-04-28"},
            "repositories": rows,
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "snapshot.json"
            source.write_text(json.dumps(snapshot))
            build_outputs(source, root)
            self.assertTrue((root / "reports" / "TOP_100_REPOSITORY_RADAR.md").is_file())
            self.assertIn("window.RADAR_DATA", (root / "site" / "data.js").read_text())


if __name__ == "__main__":
    unittest.main()
