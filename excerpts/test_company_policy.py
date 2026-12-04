"""Tests from Name Tag's suite for the employer-company policy. No network.
Run from the top of the repo: python3 -m unittest discover -s excerpts -v"""
import unittest

import company_policy as S

CFG = {"mode": "dry-run", "create_missing_companies": True}


class Companies(unittest.TestCase):
    row = {"matched": "y", "company_domain": "Acme.example", "company_name": "Acme Corp"}

    def test_generic_employers_and_disputed_employers_link_nothing(self):
        # GUARDS: 2 October 2026, the first dry run. Clay paired "Independent" with an
        # unrelated organisation's domain, which would have tied a freelancer to a
        # company they never worked for. Also a buyer who typed their new employer
        # while LinkedIn still shows the old one.
        for name in ("Independent", "Self-employed", "Stealth Startup", "Retired", ""):
            self.assertEqual(S.company_plan({}, {**self.row, "company_name": name}, "C2", CFG, {"acme.example"}),
                             ("skip", "generic-employer"), name)
        self.assertEqual(S.company_plan({"company": "Globex"}, self.row, "C2", CFG, set()), ("skip", "employer-disagrees"))
        self.assertEqual(S.company_plan({"company": "ACME corp."}, self.row, "C2", CFG, set()), ("create", "acme.example", "Acme Corp"))

    def test_rows_for_resolve_withholds_the_domain_the_engine_would_act_on(self):
        # GUARDS: the two steps disagreeing: this policy says "skip" while the step that
        # writes to HubSpot sees the domain and associates the company anyway.
        rows = {"a@gmail.com": {**self.row, "company_name": "Independent", "company_domain": "unrelated-org.example"},
                "b@gmail.com": dict(self.row),
                "c@gmail.com": {**self.row, "matched": "n"}}
        targets = {"a@gmail.com": {}, "b@gmail.com": {"company": "Globex"}, "c@gmail.com": {}}
        by = {em: r for em, r in zip(rows, S.rows_for_resolve(targets, rows, CFG, set()))}
        self.assertEqual(by["a@gmail.com"]["company_domain"], "")
        self.assertEqual(by["b@gmail.com"]["company_domain"], "")
        self.assertEqual(by["c@gmail.com"]["company_domain"], "Acme.example")   # a miss: nothing to withhold, row untouched
        self.assertEqual(rows["a@gmail.com"]["company_domain"], "unrelated-org.example")  # Clay's own answer is never edited

    def test_associate_create_skip(self):
        # GUARDS: duplicate company records, a person moved off a company someone already
        # chose for them, and a personal domain treated as an employer.
        self.assertEqual(S.company_plan({}, self.row, "C2", CFG, {"acme.example"}), ("associate", "acme.example"))
        self.assertEqual(S.company_plan({}, self.row, "C2", CFG, set()), ("create", "acme.example", "Acme Corp"))
        off = {**CFG, "create_missing_companies": False}
        self.assertEqual(S.company_plan({}, self.row, "C2", off, set()), ("skip", "off"))
        self.assertEqual(S.company_plan({"associatedcompanyid": "99"}, self.row, "C2", CFG, set()), ("skip", "has-company"))
        self.assertEqual(S.company_plan({}, {**self.row, "company_domain": "gmail.com"}, "C2", CFG, set()), ("skip", "personal-domain"))
        self.assertEqual(S.company_plan({}, {**self.row, "company_domain": ""}, "C2", CFG, set()), ("skip", "no-domain"))
        self.assertEqual(S.company_plan({}, self.row, "C3", CFG, set()), ("skip", "not-matched"))

    def test_typed_vs_clay(self):
        # GUARDS: "Acme" and "Acme Corp" counted as a disagreement, which would leave
        # most people without their company.
        self.assertIsNone(S.typed_vs_clay({"company": "Acme Corp"}, {"company_name": "Acme"}))
        self.assertIsNone(S.typed_vs_clay({"company": ""}, {"company_name": "Acme"}))
        self.assertEqual(S.typed_vs_clay({"company": "Globex"}, {"company_name": "Acme"}), ("Globex", "Acme"))


if __name__ == "__main__":
    unittest.main()
