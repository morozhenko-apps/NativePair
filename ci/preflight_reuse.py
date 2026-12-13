#!/usr/bin/env python3
"""Conservative local reuse of authoritative GitHub PR preflight evidence."""
import datetime
import json
import os
import re
import time
import urllib.request
from urllib.parse import quote

SHA = re.compile(r"[0-9a-f]{40}\Z")
JOB = "Rust quality gate"


def sha(value):
    return isinstance(value, str) and SHA.fullmatch(value) is not None


def timestamp(value):
    return datetime.datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def verified(read, repository, branch, before, after):
    """Missing or inconsistent evidence always requires full push validation."""
    if branch not in ("dev", "main") or not sha(before) or not sha(after) or before == after:
        return False
    if before == "0" * 40:
        return False
    prefix = f"/repos/{repository}"
    try:
        prs = read(f"{prefix}/commits/{after}/pulls?per_page=30")
        if not isinstance(prs, list) or len(prs) >= 30:
            return False
        candidates = [
            p for p in prs
            if p["state"] == "closed" and p["merge_commit_sha"] == after
            and p["merged_at"] and p["base"]["ref"] == branch
            and p["base"]["sha"] == before and p["base"]["repo"]["full_name"] == repository
            and p["head"]["repo"]["full_name"] == repository and sha(p["head"]["sha"])
            and type(p["number"]) is int and p["number"] > 0
        ]
        if len(candidates) != 1:
            return False
        pr = candidates[0]
        head = pr["head"]
        merged_at = timestamp(pr["merged_at"])
        runs = read(f"{prefix}/actions/workflows/ci.yml/runs?event=pull_request&head_sha={quote(head['sha'])}&per_page=30")
        runs_list = runs["workflow_runs"]
        if not isinstance(runs_list, list) or len(runs_list) >= 30 or runs["total_count"] != len(runs_list):
            return False
        target = read(f"{prefix}/git/commits/{after}")
        tree = target["tree"]["sha"]
        if target["sha"] != after or not sha(tree):
            return False
        for run in runs_list:
            marker = f"preflight-pr-v1:{pr['number']}:"
            if (
                run["event"] != "pull_request" or run["status"] != "completed"
                or run["conclusion"] != "success" or run["head_sha"] != head["sha"]
                or run["head_branch"] != head["ref"] or timestamp(run["created_at"]) > merged_at
                or type(run["id"]) is not int or run["id"] <= 0
                or type(run["run_attempt"]) is not int or run["run_attempt"] <= 0
                or not run["display_title"].startswith(marker)
            ):
                continue
            tested_sha = run["display_title"][len(marker):]
            if not sha(tested_sha):
                continue
            tested = read(f"{prefix}/git/commits/{tested_sha}")
            if (
                tested["sha"] != tested_sha or tested["tree"]["sha"] != tree
                or [p["sha"] for p in tested["parents"]] != [before, head["sha"]]
            ):
                continue
            jobs = read(f"{prefix}/actions/runs/{run['id']}/attempts/{run['run_attempt']}/jobs?per_page=100")
            actual = jobs["jobs"]
            if not isinstance(actual, list) or len(actual) >= 100 or jobs["total_count"] != len(actual):
                continue
            if any(
                j["status"] != "completed" or j["conclusion"] not in ("success", "skipped")
                or timestamp(j["completed_at"]) > merged_at for j in actual
            ):
                continue
            if sorted(j["name"] for j in actual if j["conclusion"] == "success") != [JOB]:
                continue
            # The required job must actually execute its native quality steps.
            job = next(j for j in actual if j["conclusion"] == "success")
            needed = {"Check formatting", "Run Clippy", "Run tests", "Check shell syntax and executable permissions",
                      "Compile M1 Python probe modules (fast syntax smoke)", "Verify exact integration identity",
                      "Verify CI admission contract"}
            steps = job["steps"]
            if not isinstance(steps, list) or any(
                sum(s["name"] == name and s["status"] == "completed" and s["conclusion"] == "success"
                    for s in steps) != 1 for name in needed
            ):
                continue
            return True
    except (OSError, ValueError, KeyError, TypeError, AttributeError, StopIteration, OverflowError):
        return False
    return False


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def api_reader(token):
    opener = urllib.request.build_opener(NoRedirect())
    deadline = time.monotonic() + 15

    def read(path):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Evidence lookup budget exhausted")
        request = urllib.request.Request(
            "https://api.github.com" + path,
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "nativepair-ci"},
        )
        with opener.open(request, timeout=min(remaining, 5)) as response:
            data = response.read(2 * 1024 * 1024 + 1)
        if len(data) > 2 * 1024 * 1024 or time.monotonic() > deadline:
            raise ValueError("Evidence limit exceeded")
        return json.loads(data)

    return read


def main():
    reuse = False
    try:
        env = os.environ
        repository = env["GITHUB_REPOSITORY"]
        if env["GITHUB_EVENT_NAME"] == "push" and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
            with open(env["GITHUB_EVENT_PATH"], "rb") as event:
                raw = event.read(4 * 1024 * 1024 + 1)
            if len(raw) > 4 * 1024 * 1024:
                raise ValueError("Event limit exceeded")
            payload = json.loads(raw)
            branch = env["GITHUB_REF_NAME"]
            token = env.get("GH_TOKEN", "")
            if (
                token and branch in ("dev", "main") and env["GITHUB_REF"] == f"refs/heads/{branch}"
                and payload["ref"] == env["GITHUB_REF"] and payload["after"] == env["GITHUB_SHA"]
                and payload["repository"]["full_name"] == repository
                and payload.get("forced") is False and payload.get("deleted") is False
            ):
                reuse = verified(api_reader(token), repository, branch, payload["before"], payload["after"])
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        reuse = False
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        output.write(f"reuse={str(reuse).lower()}\n")
    print("Exact PR preflight evidence verified." if reuse else "Normal quality validation required.")


if __name__ == "__main__":
    main()
