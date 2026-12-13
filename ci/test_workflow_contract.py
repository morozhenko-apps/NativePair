from pathlib import Path
import unittest

TEXT = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")


class WorkflowTest(unittest.TestCase):
    def test_branch_pr_manual_and_tag_admission(self):
        self.assertIn("push:\n    branches:\n      - main\n      - dev\n    tags:", TEXT)
        self.assertIn("pull_request:\n    branches:\n      - main\n      - dev", TEXT)
        self.assertIn("workflow_dispatch:", TEXT)
        self.assertIn("preflight-pr-v1:{0}:{1}", TEXT)
        self.assertIn("cancel-in-progress: ${{ github.event_name == 'pull_request' }}", TEXT)
        self.assertNotIn("paths-ignore:", TEXT)

    def test_reuse_only_on_branch_push_and_native_checks_preserved(self):
        quick, package = TEXT.split("\n  package-deb:\n", 1)
        self.assertIn("if: github.event_name == 'push' && github.ref_type == 'branch'", quick)
        self.assertIn("python3 ci/preflight_reuse.py", quick)
        self.assertEqual(quick.count("if: steps.reuse.outputs.reuse != 'true'"), 7)
        for command in ("cargo fmt --all -- --check", "cargo clippy --workspace --all-targets --all-features -- -D warnings",
                        "cargo test --workspace --all-features", "python3 ci/ci-pr-identity.py"):
            self.assertIn(command, quick)
        self.assertNotIn("steps.reuse", package)
        self.assertNotIn("self-hosted", TEXT)

    def test_tag_package_contract(self):
        quick, package = TEXT.split("\n  package-deb:\n", 1)
        self.assertIn("if: github.ref_type == 'tag'", package)
        self.assertIn("needs: rust", package)
        self.assertLess(package.index("cargo build --workspace --locked"), package.index("python3 -m unittest discover -s scripts/tests -v"))
        self.assertLess(package.index("Verify Debian package"), package.index("Upload Debian package"))
        self.assertLess(package.index("Install and smoke Debian package"), package.index("Upload Debian package"))
        self.assertIn('test "$(dpkg-deb --field "$package_path" Version)" = "$expected_version"', package)
        self.assertIn("retention-days: 1", package)
        self.assertIn("${{ steps.package.outputs.path }}.sha256", package)
        self.assertNotIn("artifacts/nativepair_*.deb", package)
        self.assertNotIn("actions/upload-artifact", quick)


if __name__ == "__main__":
    unittest.main()
