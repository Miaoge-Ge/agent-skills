"""Offline tests for GitHub search evidence, ranking, and lookup budgets."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import scan_skill_repos as scan


def repo(name, stars=2500, **extra):
    return {"full_name": f"org/{name}", "name": name, "html_url": f"https://github.com/org/{name}",
            "stargazers_count": stars, "license": {"spdx_id": "MIT"}, **extra}


def code_hit(full_name, path="SKILL.md", **extra):
    return {"repository": {"full_name": full_name, **extra}, "path": path}


class TestDiscovery(unittest.TestCase):
    def test_default_queries_cover_skill_topics_and_install_command(self):
        self.assertIn("topic:claude-code-skills", scan.DEFAULT_QUERIES)
        self.assertIn("topic:codex-skills", scan.DEFAULT_QUERIES)
        self.assertIn('"npx skills add" in:readme', scan.DEFAULT_QUERIES)

    def test_repository_search_is_public_and_capped_at_github_window(self):
        items = [repo("visible"), repo("hidden", private=True), repo("internal", visibility="internal")]
        with mock.patch.object(scan, "try_gh_json", return_value={"items": [*items, *[items[0]] * 97]}) as api:
            self.assertEqual({"org/visible"}, set(scan.search("topic:codex-skills", 2000, 100)))
        self.assertEqual(10, api.call_count)
        for page, call in enumerate(api.call_args_list, 1):
            params = parse_qs(urlsplit(call.args[0]).query)
            self.assertEqual([f"{page}"], params["page"])
            self.assertIn("is:public", params["q"][0].split())
            self.assertIn("stars:>=2000", params["q"][0].split())

    def test_queries_and_paths_merge_without_spending_code_budget_on_overlaps(self):
        install, readme = scan.INSTALL_QUERY, '"SKILL.md" in:readme'
        focused, broad, hidden = repo("toolbox"), repo("platform", 100000), repo("unlisted")
        by_query = {install: [focused], readme: [focused, broad]}
        code = [code_hit("ORG/Known"), code_hit("Org/Skip"), code_hit("org/Private", private=True),
                code_hit("ORG/Toolbox", "collection/tool/SKILL.md"), code_hit("org/unlisted"),
                code_hit("org/toolbox"), code_hit("org/over-budget")]

        def search(query, min_stars, pages):
            return {item["full_name"].lower(): item for item in by_query[query]}

        def find(item, verify):
            self.assertTrue(verify)
            self.assertEqual({install, readme}, item["_queries"])
            return True, item["_skill_path"]

        with mock.patch.object(scan, "existing_repos", return_value={"org/known"}), \
             mock.patch.object(scan, "search", side_effect=search) as search_mock, \
             mock.patch.object(scan, "try_gh_json", return_value={"items": code}) as api, \
             mock.patch.object(scan, "graphql_repo_metadata", return_value={"org/unlisted": hidden}) as metadata, \
             mock.patch.object(scan, "find_skill", side_effect=find) as finder, \
             mock.patch.object(scan, "resolve_version", return_value="1.0.0"):
            result = scan.build_candidates(2000, 1, 1, queries=[install, readme, install],
                                           excludes=["ORG/SKIP"], max_code_repos=1)
        metadata.assert_called_once_with(["org/unlisted"])
        self.assertEqual(2, search_mock.call_count)
        self.assertEqual(1, finder.call_count)
        api.assert_called_once()
        self.assertIn("is:public", parse_qs(urlsplit(api.call_args.args[0]).query)["q"][0].split())
        self.assertEqual([("org/toolbox", "SKILL.md")], [(r["full_name"], r["skill_path"]) for r in result])

    def test_skipped_repos_do_not_exhaust_first_code_page(self):
        irrelevant = [code_hit("Org/Listed"), code_hit("org/excluded")] * 50
        pages = [{"items": irrelevant}, {"items": [code_hit("org/new")]}]
        with mock.patch.object(scan, "try_gh_json", side_effect=pages) as api:
            hits = scan.search_code_repos(2, 1, skipped={"org/listed", "org/excluded"})
        self.assertEqual(2, api.call_count)
        self.assertEqual({"org/new"}, set(hits))

    def test_focus_beats_popularity_and_ties_use_stars_then_name(self):
        focused = [repo("project-skills"), repo("project", topics=["claude-code-skills"]),
                   repo("toolbox", description="A collection of agent skills"), repo("tool", _skill_path="SKILL.md")]
        incidental = repo("popular", 100000, _skill_path="examples/agent/SKILL.md")
        for item in focused:
            with self.subTest(name=item["name"]):
                self.assertLess(scan.discovery_rank(item), scan.discovery_rank(incidental))
        tied = sorted([repo("b"), repo("a"), repo("c", 5000)], key=scan.discovery_rank)
        self.assertEqual(["c", "a", "b"], [r["name"] for r in tied])

    def test_metadata_filters_precede_verification_budget_and_limit_counts_accepts(self):
        items = [repo("old-skills", archived=True), repo("fork-skills", fork=True),
                 repo("nolicense-skills", license=None), repo("small-skills", 1),
                 repo("empty", 4000), repo("valid", 3000)]
        for budget, attempts, count in [(1, 1, 0), (2, 2, 1), (None, 2, 1)]:
            with self.subTest(budget=budget), \
                 mock.patch.object(scan, "existing_repos", return_value=set()), \
                 mock.patch.object(scan, "search", return_value={r["full_name"]: r for r in items}), \
                 mock.patch.object(scan, "find_skill", side_effect=[(False, None), (True, "SKILL.md")]) as finder, \
                 mock.patch.object(scan, "resolve_version", return_value="1.0.0"):
                result = scan.build_candidates(2000, 1, 1, queries=["query"], code_search=False, max_verify=budget)
                self.assertEqual(count, len(result))
                names = [c.args[0]["name"] for c in finder.call_args_list]
                self.assertEqual(["empty", "valid"][:attempts], names)


if __name__ == "__main__":
    unittest.main()
