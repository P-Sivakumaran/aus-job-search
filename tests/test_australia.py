import json
import sys
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "berlin-job-search" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import search
from _common import salary_text, city_alias, city_location_matches, linkedin_location_and_geo_id, location_country
from search import (
    AU_DEFAULT_SOURCES,
    DEFAULT_COMPANIES_AU,
    SOURCE_FETCHERS,
    fetch_adzuna,
    filter_jobs,
    parse_adzuna,
)

ADZUNA_PAYLOAD = {
    "results": [
        {
            "id": "5001",
            "title": "Senior Software Engineer",
            "company": {"display_name": "Example Pty Ltd"},
            "location": {"display_name": "Sydney, New South Wales"},
            "redirect_url": "https://www.adzuna.com.au/details/5001",
            "created": "2026-12-01T03:00:00Z",
            "salary_min": 150000,
            "salary_max": 180000,
            "salary_is_predicted": "0",
            "contract_time": "full_time",
            "contract_type": "permanent",
            "description": "Build services in Python. Full working rights in Australia required.",
        },
        {
            "id": "5002",
            "title": "Software Engineer",
            "company": {"display_name": "Other Co"},
            "location": {"display_name": "Melbourne, Victoria"},
            "redirect_url": "https://www.adzuna.com.au/details/5002",
            "created": "2026-12-01T04:00:00Z",
            "salary_min": 120000,
            "salary_is_predicted": "1",
            "description": "Estimated salary only.",
        },
    ]
}


def args(**overrides):
    values = dict(
        what="software engineer", where="Sydney", radius=25, days=7, max_pages=1, with_description=False,
        remote=False, english_only=False, no_german_required=False, salary_disclosed=False, title_match=False,
    )
    values.update(overrides)
    return Namespace(**values)


class AustralianCityTests(unittest.TestCase):
    def test_cities_resolve_to_linkedin_geo_ids(self):
        cases = {
            "Sydney": ("Sydney, New South Wales, Australia", "104769905"),
            "melbourne": ("Melbourne, Victoria, Australia", "100992797"),
            "Brisbane": ("Brisbane, Queensland, Australia", "104468365"),
            "Perth": ("Perth, Western Australia, Australia", "103392068"),
            "Adelaide": ("Adelaide, South Australia, Australia", "107042567"),
            "Canberra": ("Canberra, Australian Capital Territory, Australia", "106089960"),
            "Gold Coast": ("Gold Coast, Queensland, Australia", "106365606"),
            "Australia": ("Australia", "101452733"),
        }
        for where, expected in cases.items():
            with self.subTest(where=where):
                self.assertEqual(linkedin_location_and_geo_id(where), expected)
                self.assertEqual(location_country(where), "au")

    def test_german_cities_and_unknown_places_stay_german(self):
        self.assertEqual(location_country("Berlin"), "de")
        self.assertEqual(location_country("Atlantis"), "de")
        self.assertEqual(location_country(None), "de")

    def test_ats_location_strings_match_cities(self):
        self.assertTrue(city_location_matches("Sydney", "AU - NSW - Sydney - The Brewery"))
        self.assertTrue(city_location_matches("Melbourne", "AU: Melbourne: (260 Burwood Rd)"))
        self.assertTrue(city_location_matches("Brisbane", "Brisbane, QLD, au"))
        self.assertFalse(city_location_matches("Sydney", "Melbourne, VIC, au"))

    def test_australia_matches_states_but_not_washington(self):
        self.assertTrue(city_location_matches("Australia", "AU - NSW - Remote"))
        self.assertTrue(city_location_matches("Australia", "Remote - Australia"))
        self.assertFalse(city_location_matches("Australia", "Seattle, WA"))
        self.assertEqual(city_alias("WA"), None)


class AustralianDefaultsTests(unittest.TestCase):
    def run_with_capture(self, **params):
        seen = {}

        def fake(source):
            def fetch(a):
                seen.setdefault("sources", []).append(source)
                seen["companies"] = a.companies
                return [], []
            return fetch

        fetchers = {name: fake(name) for name in SOURCE_FETCHERS}
        with patch.dict(search.SOURCE_FETCHERS, fetchers, clear=True):
            search.run_search({"what": "engineer", **params})
        return seen

    def test_australian_place_switches_default_sources_and_catalog(self):
        seen = self.run_with_capture(where="Sydney")
        self.assertEqual(seen["sources"], list(AU_DEFAULT_SOURCES))
        self.assertEqual(seen["companies"], str(DEFAULT_COMPANIES_AU))

    def test_explicit_sources_are_kept(self):
        seen = self.run_with_capture(where="Sydney", sources="linkedin")
        self.assertEqual(seen["sources"], ["linkedin"])

    def test_german_place_keeps_german_defaults(self):
        seen = self.run_with_capture(where="Berlin")
        self.assertIn("ba", seen["sources"])
        self.assertNotIn("adzuna", seen["sources"])

    def test_australian_catalog_is_well_formed(self):
        companies = json.loads(DEFAULT_COMPANIES_AU.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(companies), 20)
        for company in companies:
            with self.subTest(company=company.get("name")):
                self.assertIn(company["ats"], {"greenhouse", "lever", "ashby", "smartrecruiters", "workable"})
                self.assertTrue(company["slug"])
                self.assertEqual(location_country(company["city"]), "au")
                self.assertTrue(company["career_page"].startswith("https://"))


class AdzunaTests(unittest.TestCase):
    def test_parse_keeps_stated_salary_and_drops_predicted(self):
        jobs = parse_adzuna(ADZUNA_PAYLOAD)
        self.assertEqual(len(jobs), 2)
        first, second = jobs
        self.assertEqual(first["source"], "adzuna")
        self.assertEqual(first["company"], "Example Pty Ltd")
        self.assertEqual(first["location"], "Sydney, New South Wales")
        self.assertEqual(first["posted"], "2026-12-01")
        self.assertEqual(first["salary"], "150000–180000 AUD")
        self.assertEqual(first["employment_type"], "full_time, permanent")
        self.assertIsNone(second["salary"])

    def test_small_stated_salaries_are_dropped_as_ambiguous(self):
        payload = {"results": [
            dict(ADZUNA_PAYLOAD["results"][0], id="k", salary_min=180, salary_max=240),
            dict(ADZUNA_PAYLOAD["results"][0], id="d", salary_min=1075, salary_max=1075),
        ]}
        self.assertEqual([job["salary"] for job in parse_adzuna(payload)], [None, None])

    def test_missing_key_skips_without_a_request(self):
        with patch.object(search, "secret", return_value=None), patch.object(search, "request_json") as request:
            jobs, errors = fetch_adzuna(args())
        self.assertEqual(jobs, [])
        self.assertTrue(errors[0].startswith("skipped: no Adzuna key"))
        request.assert_not_called()

    def test_request_carries_city_radius_and_age(self):
        keys = {"ADZUNA_APP_ID": "id123", "ADZUNA_APP_KEY": "key456"}
        with patch.object(search, "secret", side_effect=lambda env, _service: keys[env]), \
                patch.object(search, "request_json", return_value=ADZUNA_PAYLOAD) as request:
            jobs, errors = fetch_adzuna(args(where="sydney", radius=10, days=3))
        self.assertEqual((len(jobs), errors), (2, []))
        url = request.call_args.args[0]
        self.assertTrue(url.startswith("https://api.adzuna.com/v1/api/jobs/au/search/1?"))
        for part in ("where=Sydney", "distance=10", "max_days_old=3", "title_only=software+engineer"):
            self.assertIn(part, url)

    def test_whole_country_search_sends_no_where(self):
        with patch.object(search, "secret", return_value="x"), \
                patch.object(search, "request_json", return_value={"results": []}) as request:
            fetch_adzuna(args(where="Australia"))
        self.assertNotIn("where=", request.call_args.args[0])

    def test_errors_never_contain_the_key(self):
        keys = {"ADZUNA_APP_ID": "id123", "ADZUNA_APP_KEY": "key456"}
        boom = RuntimeError("failed for https://api.adzuna.com/?app_id=id123&app_key=key456")
        with patch.object(search, "secret", side_effect=lambda env, _service: keys[env]), \
                patch.object(search, "request_json", side_effect=boom):
            _jobs, errors = fetch_adzuna(args())
        self.assertNotIn("key456", errors[0])
        self.assertNotIn("id123", errors[0])

    def test_remote_filter_accepts_australia_wide_remote(self):
        job = {"source": "ats", "title": "Software Engineer", "location": "Remote - Australia", "remote": True}
        kept = filter_jobs([job], args(where="Sydney", remote=True, days=0))
        self.assertEqual(kept, [job])


class LimitFairShareTests(unittest.TestCase):
    def jobs(self, source, count, day):
        return [
            {"source": source, "title": "Engineer {}".format(i), "company": "{} {}".format(source, i),
             "location": "Sydney", "url": "https://{}.example/{}".format(source, i), "posted": day}
            for i in range(count)
        ]

    def run_limited(self, limit):
        results = {
            "adzuna": self.jobs("adzuna", 50, "2026-12-02"),
            "ats": self.jobs("ats", 5, "2026-11-20"),
            "linkedin": self.jobs("linkedin", 5, "2026-11-25"),
        }
        fetchers = {name: (lambda a, name=name: (results.get(name, []), [])) for name in SOURCE_FETCHERS}
        with patch.dict(search.SOURCE_FETCHERS, fetchers, clear=True), \
                patch.object(search, "filter_jobs", lambda jobs, a: jobs):
            return search.run_search({
                "what": "engineer", "where": "Sydney", "sources": "adzuna,ats,linkedin", "limit": limit,
            })["jobs"]

    def test_limit_keeps_every_source(self):
        jobs = self.run_limited(15)
        counts = {source: sum(1 for job in jobs if job["source"] == source) for source in ("adzuna", "ats", "linkedin")}
        self.assertEqual(counts, {"adzuna": 5, "ats": 5, "linkedin": 5})

    def test_output_is_still_newest_first(self):
        posted = [job["posted"] for job in self.run_limited(15)]
        self.assertEqual(posted, sorted(posted, reverse=True))

    def test_no_truncation_means_no_change(self):
        self.assertEqual(len(self.run_limited(100)), 60)


class AshbyCompensationTests(unittest.TestCase):
    # Shape from the live Ashby posting API (Airwallex, AU - Sydney, 2026-12-02).
    COMPENSATION = {
        "compensationTierSummary": "$150K – $250K • Offers Equity • Offers Bonus",
        "summaryComponents": [
            {"compensationType": "Salary", "interval": "1 YEAR", "currencyCode": "AUD",
             "minValue": 150000, "maxValue": 250000},
            {"compensationType": "EquityPercentage", "interval": "NONE", "currencyCode": None,
             "minValue": None, "maxValue": None},
        ],
    }

    def test_salary_component_is_used(self):
        self.assertEqual(salary_text(self.COMPENSATION), "150000–250000 AUD")

    def test_stated_currency_is_kept_as_given(self):
        comp = {"summaryComponents": [dict(self.COMPENSATION["summaryComponents"][0], currencyCode="USD")]}
        self.assertEqual(salary_text(comp), "150000–250000 USD")

    def test_non_yearly_pay_says_its_period(self):
        comp = {"summaryComponents": [{"compensationType": "Salary", "interval": "1 MONTH",
                                       "currencyCode": "AUD", "minValue": 9000, "maxValue": 11000}]}
        self.assertEqual(salary_text(comp), "9000–11000 AUD per month")

    def test_summary_text_is_the_fallback(self):
        self.assertEqual(salary_text({"compensationTierSummary": "$150K – $250K"}), "$150K – $250K")

    def test_equity_only_gives_no_salary(self):
        comp = {"compensationTierSummary": "Offers Equity",
                "summaryComponents": [self.COMPENSATION["summaryComponents"][1]]}
        self.assertIsNone(salary_text(comp))

    def test_ashby_jobs_carry_the_salary(self):
        payload = {"jobs": [{"title": "Engineer", "location": "AU - Sydney", "jobUrl": "https://jobs.ashbyhq.com/a/1",
                             "publishedAt": "2026-12-01", "compensation": self.COMPENSATION}]}
        jobs = search.parse_ashby(payload, {"name": "Airwallex"})
        self.assertEqual(jobs[0]["salary"], "150000–250000 AUD")


class AustralianOutputTests(unittest.TestCase):
    def test_job_records_carry_work_rights(self):
        job = search.make_job("ats", "Engineer", "Co", "Canberra", "https://x/1",
                              description="Must hold a Baseline clearance.")
        self.assertEqual((job["work_rights"], job["clearance"]), ("citizen", "Baseline"))

    def test_markdown_swaps_german_column_for_work_rights(self):
        job = {"title": "Engineer", "company": "Co", "location": "Canberra", "posted": "2026-12-01",
               "remote": False, "german_required": "unknown", "work_rights": "citizen",
               "clearance": "NV1", "source": "ats", "url": "https://x/1", "new": True}
        au = search.format_markdown([job], {}, "au")
        self.assertIn("Work rights", au)
        self.assertIn("citizen (NV1 clearance)", au)
        self.assertIn("| German |", search.format_markdown([job], {}))


if __name__ == "__main__":
    unittest.main()
