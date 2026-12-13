"""Exercise the local admission proof and fail-closed paths."""
import copy
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location("reuse", Path(__file__).with_name("preflight_reuse.py"))
reuse = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reuse)

REPO = "example/service"
BASE, HEAD, AFTER, TESTED, TREE = (letter * 40 for letter in "abcde")
PREFIX = f"/repos/{REPO}"
MERGED = "2026-01-02T00:00:00Z"
DONE = "2026-01-01T00:00:00Z"
STEPS = [{"name": name, "status": "completed", "conclusion": "success"} for name in
         ("Check formatting", "Run Clippy", "Run tests", "Check shell syntax and executable permissions",
          "Compile M1 Python probe modules (fast syntax smoke)", "Verify exact integration identity",
          "Verify CI admission contract")]


class PreflightReuseTest(unittest.TestCase):
    def setUp(self):
        self.pr = {"state": "closed", "number": 7, "merge_commit_sha": AFTER, "merged_at": MERGED,
                   "base": {"ref": "dev", "sha": BASE, "repo": {"full_name": REPO}},
                   "head": {"ref": "task", "sha": HEAD, "repo": {"full_name": REPO}}}
        self.run = {"event": "pull_request", "status": "completed", "conclusion": "success",
                    "head_sha": HEAD, "head_branch": "task", "created_at": DONE, "id": 8, "run_attempt": 1,
                    "display_title": f"preflight-pr-v1:7:{TESTED}"}
        self.target = {"sha": AFTER, "tree": {"sha": TREE}}
        self.tested = {"sha": TESTED, "tree": {"sha": TREE}, "parents": [{"sha": BASE}, {"sha": HEAD}]}
        self.job = {"name": reuse.JOB, "status": "completed", "conclusion": "success",
                    "completed_at": DONE, "steps": copy.deepcopy(STEPS)}
        self.prs = [self.pr]
        self.runs = {"total_count": 1, "workflow_runs": [self.run]}
        self.jobs = {"total_count": 2, "jobs": [self.job, {"name": "Debian release package gate",
                      "status": "completed", "conclusion": "skipped", "completed_at": DONE}]}

    def read(self, path):
        return {
            f"{PREFIX}/commits/{AFTER}/pulls?per_page=30": self.prs,
            f"{PREFIX}/actions/workflows/ci.yml/runs?event=pull_request&head_sha={HEAD}&per_page=30": self.runs,
            f"{PREFIX}/git/commits/{AFTER}": self.target,
            f"{PREFIX}/git/commits/{TESTED}": self.tested,
            f"{PREFIX}/actions/runs/8/attempts/1/jobs?per_page=100": self.jobs,
        }[path]

    def check(self, branch="dev", before=BASE, after=AFTER):
        return reuse.verified(self.read, REPO, branch, before, after)

    def test_exact_merge_and_tree(self):
        self.assertTrue(self.check())
        self.pr["base"]["ref"] = "main"
        self.assertTrue(self.check("main"))

    def test_direct_push_and_ambiguous_pr(self):
        self.prs.clear()
        self.assertFalse(self.check())
        self.prs.extend([self.pr, self.pr])
        self.assertFalse(self.check())

    def test_incorrect_base_repository_or_target(self):
        for key, value in (("ref", "main"), ("sha", HEAD), ("repo", {"full_name": "other/repo"})):
            with self.subTest(key=key):
                previous = self.pr["base"][key]
                self.pr["base"][key] = value
                self.assertFalse(self.check())
                self.pr["base"][key] = previous
        self.pr["merge_commit_sha"] = HEAD
        self.assertFalse(self.check())

    def test_wrong_tree_and_parent_order(self):
        self.tested["tree"]["sha"] = HEAD
        self.assertFalse(self.check())
        self.tested["tree"]["sha"] = TREE
        self.tested["parents"].reverse()
        self.assertFalse(self.check())

    def test_failed_skipped_or_pending_run(self):
        for status in ("failure", "skipped", "cancelled", "neutral", None):
            with self.subTest(status=status):
                self.run["conclusion"] = status
                self.assertFalse(self.check())
        self.run["conclusion"] = "success"
        self.run["status"] = "in_progress"
        self.assertFalse(self.check())

    def test_wrong_scope_and_skipped_required_step(self):
        self.job["name"] = "Unrelated"
        self.assertFalse(self.check())
        self.job["name"] = reuse.JOB
        self.job["steps"][0]["conclusion"] = "skipped"
        self.assertFalse(self.check())

    def test_late_job_and_incomplete_api(self):
        self.job["completed_at"] = "2026-01-03T00:00:00Z"
        self.assertFalse(self.check())
        self.job["completed_at"] = DONE
        self.jobs["total_count"] = 3
        self.assertFalse(self.check())

    def test_missing_api_and_non_branch(self):
        def fail(_):
            raise OSError()
        self.assertFalse(reuse.verified(fail, REPO, "dev", BASE, AFTER))
        for branch in ("v1.0.0", "task", ""):
            self.assertFalse(self.check(branch))
        self.assertFalse(self.check(before="0" * 40))
        self.assertFalse(self.check(before=AFTER))
        self.assertFalse(self.check(after="invalid"))


if __name__ == "__main__":
    unittest.main()
