import datetime as dt
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "aus-job-search" / "scripts"))

from analyze_au import work_rights
from analyze_jd import analyze

AS_OF = dt.date(2026, 12, 2)


class WorkRightsTests(unittest.TestCase):
    def check(self, text, requirement, clearance=None, sponsorship="not_stated"):
        result = work_rights(text)
        self.assertEqual(result["requirement"], requirement, result)
        self.assertEqual(result["clearance"], clearance, result)
        self.assertEqual(result["sponsorship"], sponsorship, result)
        return result

    def test_citizenship(self):
        result = self.check("Applicants must be Australian citizens. Hybrid in Canberra.", "citizen")
        self.assertEqual(result["evidence"], ["Applicants must be Australian citizens."])

    def test_citizen_or_pr(self):
        self.check("This role is open to Australian citizens and permanent residents only.", "citizen_or_pr")
        self.check("You must hold permanent residency to be considered.", "citizen_or_pr")

    def test_citizen_or_pr_with_comma_and_slash(self):
        self.check("Only Australian citizens, or Australian permanent residents, may apply.", "citizen_or_pr")
        self.check("Australian citizens / permanent residents with full working rights.", "citizen_or_pr")

    def test_temporary_residents_accepted(self):
        # Live Eucalyptus wording, 2026-12-02.
        text = ("About you Australian Citizen, Australian Permanent Resident, or Temporary Resident "
                "PGY4+ Able to obtain a provider number")
        result = self.check(text, "valid_work_rights")
        self.assertIn("Temporary Resident", result["evidence"][0])

    def test_quotes_are_capped_when_the_page_has_no_full_stops(self):
        text = "word " * 200 + "Right to work in Australia " + "word " * 200
        quote = work_rights(text)["evidence"][0]
        self.assertIn("Right to work in Australia", quote)
        self.assertLessEqual(len(quote), 300)
        self.assertTrue(quote.startswith("word"))

    def test_full_work_rights(self):
        self.check("Full working rights in Australia are required.", "full_work_rights")
        self.check("You must have the right to work in Australia.", "full_work_rights")

    def test_clearance_implies_citizenship(self):
        self.check("Must hold or be able to obtain an NV1 security clearance.", "citizen", "NV1")
        self.check("A current Baseline clearance is essential.", "citizen", "Baseline")
        self.check("Requires an active AGSVA security clearance.", "citizen", "unspecified")

    def test_sponsorship(self):
        self.check("Visa sponsorship is available for the right candidate.", "not_stated", sponsorship="offered")
        self.check("Full working rights required; we are unable to offer sponsorship.",
                   "full_work_rights", sponsorship="not_offered")

    def test_silent_ad(self):
        self.check("We build developer tools. Python and AWS experience preferred.", "not_stated")


class SalaryAndVisaTests(unittest.TestCase):
    def test_aud_range_plus_super_meets_core_not_specialist(self):
        result = analyze("Salary: $120,000 - $140,000 + super. Sydney based.", as_of=AS_OF)
        self.assertEqual(result["salary"]["currency"], "AUD")
        self.assertEqual((result["salary"]["min"], result["salary"]["max"]), (120000, 140000))
        self.assertEqual(result["super_basis"], "plus_super")
        check = result["au_visa_salary_check"]
        self.assertTrue(check["core_skills"])
        self.assertFalse(check["specialist_skills"])
        self.assertEqual(check["thresholds"], {"au_csit": 79423, "au_ssit": 146576})

    def test_package_including_super_is_reduced_before_comparing(self):
        # $88,000 including 12% super is about $78,571 base: below the $79,423 CSIT.
        result = analyze("Package of $88,000 including super per annum.", as_of=AS_OF)
        self.assertEqual(result["super_basis"], "includes_super")
        check = result["au_visa_salary_check"]
        self.assertEqual(check["base_salary_min"], 78571)
        self.assertFalse(check["core_skills"])

    def test_k_suffix_and_pa(self):
        result = analyze("Base salary $150k - $170k p.a. plus super and equity refreshers later.", as_of=AS_OF)
        self.assertEqual(result["salary"]["min"], 150000)
        self.assertEqual(result["salary"]["period"], "year")

    def test_thresholds_follow_the_financial_year(self):
        text = "Salary $78,000 + super."
        self.assertTrue(analyze(text, as_of=dt.date(2026, 6, 30))["au_visa_salary_check"]["core_skills"])
        self.assertFalse(analyze(text, as_of=dt.date(2026, 7, 1))["au_visa_salary_check"]["core_skills"])

    def test_uncertain_pay_gives_no_visa_verdict(self):
        self.assertIsNone(analyze("OTE up to $180,000 + super.", as_of=AS_OF)["au_visa_salary_check"])
        self.assertIsNone(analyze("Daily rate $900 per day.", as_of=AS_OF)["au_visa_salary_check"])

    def test_company_name_on_another_line_is_not_pay_context(self):
        # Live-shaped ad: "Paddock Pay" heading, then a customer count, then the real salary.
        text = ("Senior Backend Engineer - Brisbane\nPaddock Pay\n\n"
                "We process payments for 40,000 Australian small businesses.\n\n"
                "Salary: $165,000 - $185,000 + super.")
        result = analyze(text, as_of=AS_OF)
        self.assertEqual((result["salary"]["min"], result["salary"]["currency"]), (165000, "AUD"))
        self.assertTrue(result["au_visa_salary_check"]["specialist_skills"])

    def test_euro_ads_are_unchanged(self):
        result = analyze("Bruttojahresgehalt 60.000 € - 70.000 €.", as_of=AS_OF)
        self.assertEqual(result["salary"]["currency"], "EUR")
        self.assertIsNone(result["au_visa_salary_check"])


if __name__ == "__main__":
    unittest.main()
