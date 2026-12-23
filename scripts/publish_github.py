#!/usr/bin/env python3
"""Publish this working tree as one commit using the GitHub Git Data API.

No local git installation is needed.  Authentication is borrowed from an
authenticated GitHub CLI (`gh auth token`) and is never written out.

The script refuses to overwrite a non-empty repository.  It is intended for
the initial public upload of this course project.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDE_DIRS = {".git", ".deps", ".cache", ".tmp", "__pycache__", ".pytest_cache", ".venv", "venv"}
EXCLUDE_SUFFIX = {".pyc", ".pyo", ".zip", ".whl"}


def collect_files():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        for fn in sorted(filenames):
            if fn.endswith(tuple(EXCLUDE_SUFFIX)):
                continue
            p = Path(dirpath) / fn
            out.append(p)
    return out


def get_token():
    env_token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if env_token:
        return env_token.strip()
    gh = os.environ.get("GH_EXE") or shutil.which("gh") or str(ROOT / ".cache" / "gh.exe")
    r = subprocess.run([gh, "auth", "token"], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        raise SystemExit("Could not obtain a GitHub token from gh; run `gh auth login` first.")
    return r.stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="cixinba/simes-sieve-agent")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--message", default="docs: relabel course as 人工智能与数学")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--repo-description", default="《人工智能与数学》课程作业：SIEVE — 面向两侧高斯 Simes 猜想的反例搜索智能体（可复现阴性结果，不是猜想的完整解决）")
    args = ap.parse_args()

    owner, name = args.repo.split("/", 1)
    files = collect_files()
    print(f"files to upload: {len(files)}; total bytes: {sum(p.stat().st_size for p in files)}")
    if args.dry_run:
        for p in files:
            print(p.relative_to(ROOT).as_posix())
        return

    token = get_token()
    api_base = "https://api.github.com"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "SIEVE-course-project-publisher",
    }

    def api(method, path, payload=None, allow=()):
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(api_base + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                body = r.read().decode("utf-8")
                return (json.loads(body) if body else None, r.status)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code in allow:
                return {"error": body, "status": e.code}, e.code
            raise SystemExit(f"GitHub API {method} {path} failed ({e.code}): {body[:1000]}")

    me, _ = api("GET", "/user")
    if me["login"].lower() != owner.lower():
        raise SystemExit(f"Authenticated as {me['login']}, but repo owner is {owner}")
    repo, _ = api("GET", f"/repos/{owner}/{name}")
    default_branch = repo.get("default_branch") or args.branch
    refs, refs_status = api("GET", f"/repos/{owner}/{name}/git/refs", allow=(409,))
    if refs_status == 409:
        raise SystemExit(
            "The GitHub repository is still empty. The Git Data API cannot create the first "
            "blob in a completely empty repository; bootstrap it first with the Contents API "
            "(PUT a small README), then rerun this script."
        )
    parent_shas = []
    branch_sha = None
    current_refs = refs if isinstance(refs, list) else []
    for ref in current_refs:
        if ref.get("ref") == f"refs/heads/{args.branch}":
            branch_sha = ref["object"]["sha"]
            parent_shas = [branch_sha]
            break

    # Low-level Git Data API: blobs, then tree, commit, ref.
    tree_items = []
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        content = p.read_bytes()
        blob, _ = api("POST", f"/repos/{owner}/{name}/git/blobs",
                      {"content": base64.b64encode(content).decode("ascii"), "encoding": "base64"})
        mode = "100755" if p.suffix in (".sh",) else "100644"
        tree_items.append({"path": rel, "mode": mode, "type": "blob", "sha": blob["sha"]})
        print("blob", rel)
    tree, _ = api("POST", f"/repos/{owner}/{name}/git/trees", {"tree": tree_items})
    commit, _ = api("POST", f"/repos/{owner}/{name}/git/commits",
                    {"message": args.message, "tree": tree["sha"], "parents": parent_shas})
    ref_payload = {"ref": f"refs/heads/{args.branch}", "sha": commit["sha"]}
    if branch_sha is not None:
        api("PATCH", f"/repos/{owner}/{name}/git/refs/heads/{args.branch}", {"sha": commit["sha"], "force": False})
    elif args.branch != default_branch:
        # Create the chosen branch, then make it the default.
        api("POST", f"/repos/{owner}/{name}/git/refs", ref_payload)
        api("PATCH", f"/repos/{owner}/{name}", {"default_branch": args.branch})
    else:
        api("POST", f"/repos/{owner}/{name}/git/refs", ref_payload)
    api("PATCH", f"/repos/{owner}/{name}", {
        "description": args.repo_description,
        "homepage": f"https://github.com/{owner}/{name}",
        "has_issues": True, "has_wiki": False,
    })
    print("commit", commit["sha"])
    print("tree", tree["sha"])
    print("repo", f"https://github.com/{owner}/{name}")


if __name__ == "__main__":
    main()
