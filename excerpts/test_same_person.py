"""Tests from Name Tag's suite for the name check and the link rule. No network.
The people are invented; each case keeps the shape of the real one it replaced.
Run from the top of the repo: python3 -m unittest discover -s excerpts -v"""
import unittest

import same_person as L


def rec(cid, first, last, email=None):
    return {"id": str(cid), "properties": {"firstname": first, "lastname": last, "email": email}}


def wrec(cid, first, last, email, work_email=None, linkedin=None):
    p = {"firstname": first, "lastname": last, "email": email}
    if work_email:
        p["work_email"] = work_email
    if linkedin:
        p["hs_linkedin_url"] = linkedin
    return {"id": str(cid), "properties": p}


class Names(unittest.TestCase):
    def test_case_accents_punctuation_and_spacing_do_not_matter(self):
        # GUARDS: one person on two records left unlinked because a checkout typed
        # "Ines" and a webinar form typed "Inés".
        self.assertTrue(L.names_match({"firstname": "Anne-Sophie", "lastname": "Lambert"},
                                      {"firstname": "anne sophie", "lastname": "LAMBERT"}))
        self.assertTrue(L.names_match({"firstname": "Rosalind", "lastname": "Ferris Hale"},
                                      {"firstname": "Rosalind ", "lastname": " Ferris  Hale"}))
        self.assertTrue(L.names_match({"firstname": "Inés", "lastname": "Muñoz"}, {"firstname": "Ines", "lastname": "Munoz"}))

    def test_a_different_person_or_a_bare_record_never_matches(self):
        # GUARDS: a father and son sharing a first name linked as one person, and a
        # record with no name at all "matching" anyone.
        self.assertFalse(L.names_match({"firstname": "Luis", "lastname": "Marrero"}, {"firstname": "Juan Luis", "lastname": "Marrero"}))
        self.assertFalse(L.names_match({"firstname": "Dana", "lastname": "Whitlock"}, {"firstname": "", "lastname": ""}))
        self.assertFalse(L.names_match({}, {}))


class ClayName(unittest.TestCase):
    """Clay's answer must name the person on the record before the engine writes its profile."""

    def test_agrees_across_case_nicknames_prefixes_and_long_forms(self):
        # GUARDS: the check being so strict that real people lose their profile:
        # a nickname, a middle name, a second surname.
        ok = lambda rf, rl, cf, cl: L.clay_name_agrees({"firstname": rf, "lastname": rl}, {"first_name": cf, "last_name": cl})[0]  # noqa: E731
        self.assertTrue(ok("Will", "Brandt", "Tomas Will Avery", "Brandt Ortega"))
        self.assertTrue(ok("Mike", "Smith", "Michael", "Smith"))
        self.assertTrue(ok("Dan", "Kessler", "Daniel", "Kessler"))
        self.assertTrue(ok("Rosalind", "Ferris Hale", "rosalind", "Hale"))
        self.assertTrue(ok("Inés", "Muñoz", "Ines", "Munoz"))
        self.assertTrue(ok("PAULO", "COSTA RIBEIRO", "Paulo", "Ribeiro"))

    def test_a_different_person_is_withheld(self):
        # GUARDS: 14 October 2026. Clay answered "high confidence" with a stranger whose
        # two names were the customer's, swapped, and the engine nearly wrote that
        # stranger's job onto the customer. Also the October bot signups.
        ok = lambda rf, rl, cf, cl: L.clay_name_agrees({"firstname": rf, "lastname": rl}, {"first_name": cf, "last_name": cl})  # noqa: E731
        self.assertEqual(ok("Morgan", "Reid", "Reid", "Morgan")[0], False)       # a swap is a different person until a person says otherwise
        self.assertEqual(ok("Xqvrtz", "Plokmn", "Rafael", "Duarte")[0], False)   # a bot's gibberish name
        self.assertIn("first names differ", ok("Xqvrtz", "Plokmn", "Rafael", "Duarte")[1])
        self.assertEqual(ok("Jane", "Doe", "Jane", "Smith")[0], False)
        self.assertIn("last names differ", ok("Jane", "Doe", "Jane", "Smith")[1])

    def test_a_side_with_no_name_proves_nothing_and_passes(self):
        # GUARDS: nameless signups never getting a profile. Clay resolves them from
        # the address itself, and there is no name to contradict it.
        self.assertTrue(L.clay_name_agrees({"firstname": "", "lastname": ""}, {"first_name": "Jane", "last_name": "Doe"})[0])
        self.assertTrue(L.clay_name_agrees({"firstname": "Jane", "lastname": "Doe"}, {"first_name": "", "last_name": ""})[0])
        self.assertTrue(L.clay_name_agrees({"firstname": "Jane", "lastname": ""}, {"first_name": "Jane", "last_name": "Doe"})[0])


class Blockers(unittest.TestCase):
    def test_a_matching_pair_is_clean(self):
        # GUARDS: a real pair left unlinked, so Front Desk treats one customer as two.
        self.assertEqual(L.link_blockers(rec(1, "Theo", "Lindgren"), rec(2, "Theo", "Lindgren")), [])

    def test_names_and_the_same_record_block(self):
        # GUARDS: linking on a near-miss name. "Chip" is not in the nickname table,
        # so a person decides, and the reason says why in plain words.
        self.assertEqual(L.link_blockers(rec(1, "Chip", "Halvorsen"), rec(2, "Charles", "Halvorsen")),
                         ["names differ (Chip Halvorsen vs Charles Halvorsen)"])
        self.assertEqual(L.link_blockers(rec(1, "A", "B"), rec(1, "A", "B")), ["the same record twice"])
        self.assertEqual(L.link_blockers(rec(1, "", ""), rec(2, "Amy", "Castell")), ["names differ (no name vs Amy Castell)"])

    def test_two_linkedin_profiles_are_two_people_whatever_the_names_say(self):
        # GUARDS: 14 October 2026, a father and son with the same first name and two
        # LinkedIn profiles, one step from being linked as one person.
        father = rec(1, "Luis", "Marrero"); father["properties"]["hs_linkedin_url"] = "https://linkedin.com/in/juan-luis-marrero-example"
        son = rec(2, "Luis", "Marrero"); son["properties"]["hs_linkedin_url"] = "https://www.linkedin.com/in/luis-andres-marrero-example/"
        self.assertEqual(L.link_blockers(father, son), ["different LinkedIn profiles (juan-luis-marrero-example vs luis-andres-marrero-example)"])
        same = rec(3, "Chip", "Halvorsen"); same["properties"]["hs_linkedin_url"] = "https://linkedin.com/in/chip-halvorsen-example"
        same2 = rec(4, "Chip", "Halvorsen"); same2["properties"]["hs_linkedin_url"] = "https://www.linkedin.com/in/chip-halvorsen-example/"
        self.assertEqual(L.link_blockers(same, same2), [])
        self.assertEqual(L.link_blockers(same, rec(5, "Chip", "Halvorsen")), [], "one side without a profile is no evidence either way")
        self.assertEqual(L.linkedin_slug("not a url"), "")


class AddressRule(unittest.TestCase):
    """The second business's rule: names match, or one record's Clay-found work email is
    exactly the other's primary address and the names do not conflict."""
    R = "names_or_address"

    def test_a_nameless_work_signup_links_on_the_exact_address(self):
        # GUARDS: 16 October 2026. Newsletter signups carry no name, so the names rule
        # could never link them to the person's other record.
        personal = wrec(1, "Jane", "Doe", "jane@personal.example", work_email="jane.doe@acme.example")
        work = wrec(2, "", "", "jane.doe@acme.example")
        self.assertEqual(L.link_blockers(personal, work, self.R), [])
        self.assertEqual(L.link_blockers(work, personal, self.R), [])          # either order

    def test_the_address_must_be_exact(self):
        # GUARDS: two colleagues at one company linked because their addresses look alike.
        personal = wrec(1, "Jane", "Doe", "jane@personal.example", work_email="jane.doe@acme.example")
        self.assertTrue(L.link_blockers(personal, wrec(2, "", "", "jdoe@acme.example"), self.R))

    def test_conflicting_names_still_block(self):
        # GUARDS: a shared or reassigned work address linking two different people.
        personal = wrec(1, "Jane", "Doe", "jane@personal.example", work_email="jane.doe@acme.example")
        self.assertTrue(L.link_blockers(personal, wrec(2, "John", "Smith", "jane.doe@acme.example"), self.R))
        self.assertTrue(L.link_blockers(personal, wrec(2, "Doe", "Jane", "jane.doe@acme.example"), self.R))   # a swap

    def test_nicknames_and_a_missing_last_name_do_not_conflict(self):
        # GUARDS: a genuine pair blocked because one form asked only for a first name.
        personal = wrec(1, "Daniel", "Abara", "dan@personal.example", work_email="dan@abara.example")
        self.assertEqual(L.link_blockers(personal, wrec(2, "Dan", "", "dan@abara.example"), self.R), [])

    def test_initials_and_long_forms_do_not_conflict(self):
        # GUARDS: both directions at once: "Jason P." is Jason Pruett, and Nathan
        # Ostrow is not Nathan Pellegrini.
        p = lambda f, l: wrec(1, f, l, "p@personal.example", work_email="w@acme.example")  # noqa: E731
        w = lambda f, l: wrec(2, f, l, "w@acme.example")  # noqa: E731
        self.assertEqual(L.link_blockers(p("Jason", "Pruett"), w("Jason", "P."), self.R), [])
        self.assertEqual(L.link_blockers(p("Max", "Lindner"), w("Maximilian H.", "Lindner"), self.R), [])
        self.assertEqual(L.link_blockers(p("Corinne", "V"), w("Corinne", "Vasquez"), self.R), [])
        self.assertTrue(L.link_blockers(p("Nathan", "Ostrow"), w("Nathan", "Pellegrini"), self.R))
        self.assertTrue(L.link_blockers(p("Oscar", "K"), w("Olive", "Kemper"), self.R))
        self.assertTrue(L.link_blockers(p("Jason", "Pruett"), w("Jason", "D."), self.R))

    def test_the_name_check_is_unchanged(self):
        # GUARDS: loosening the link rule quietly loosening the Clay name check with it.
        self.assertFalse(L.clay_name_agrees({"firstname": "Jason", "lastname": "P."}, {"first_name": "Jason", "last_name": "Pruett"})[0])

    def test_two_linkedin_profiles_block_even_on_the_address(self):
        # GUARDS: the address rule overriding the strongest evidence of two people.
        personal = wrec(1, "Jane", "Doe", "jane@personal.example", work_email="jane.doe@acme.example",
                        linkedin="https://www.linkedin.com/in/jane-doe-1")
        work = wrec(2, "", "", "jane.doe@acme.example", linkedin="https://www.linkedin.com/in/jane-doe-2")
        self.assertTrue(L.link_blockers(personal, work, self.R))

    def test_matching_names_link_without_an_address(self):
        # GUARDS: the address rule making the plain names rule stricter by accident.
        self.assertEqual(L.link_blockers(wrec(1, "Jane", "Doe", "a@personal.example"), wrec(2, "Jane", "Doe", "b@acme.example"), self.R), [])

    def test_no_names_and_no_address_never_link(self):
        # GUARDS: two bare records "matching" because neither says anything.
        self.assertTrue(L.link_blockers(wrec(1, "", "", "a@personal.example"), wrec(2, "", "", "b@acme.example"), self.R))

    def test_the_first_business_keeps_the_names_rule(self):
        # GUARDS: one business's looser rule leaking into the other's CRM.
        personal = wrec(1, "Jane", "Doe", "jane@personal.example", work_email="jane.doe@acme.example")
        work = wrec(2, "", "", "jane.doe@acme.example")
        self.assertTrue(L.link_blockers(personal, work))                 # default rule: names
        self.assertTrue(L.link_blockers(personal, work, "names"))


if __name__ == "__main__":
    unittest.main()
