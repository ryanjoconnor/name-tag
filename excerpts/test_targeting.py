"""Tests from Name Tag's suite for target selection. No network, and the clock is fixed.
Run from the top of the repo: python3 -m unittest discover -s excerpts -v"""
import datetime
import unittest

import targeting as S

NOW = datetime.datetime(2026, 10, 2, 15, 0, tzinfo=datetime.timezone.utc)


def contact(email, created="2026-10-01T10:00:00Z", **props):
    p = {"email": email, "createdate": created, "firstname": "Jane", "lastname": "Doe"}
    p.update(props)
    return {"id": props.get("id", "1"), "properties": p}


class Selection(unittest.TestCase):
    def test_picks_personal_unset_old_enough(self):
        # GUARDS: the job quietly selecting nobody, which looks exactly like a quiet day.
        picked, skipped = S.select_targets([contact("a@gmail.com")], S.new_ledger(), NOW)
        self.assertEqual([S.prop(c, "email") for c in picked], ["a@gmail.com"])
        self.assertEqual(dict(skipped), {})

    def test_skips_business_test_enriched_prospecting_and_too_new(self):
        # GUARDS: credits spent on people we already know, on our own test signups and
        # on cold prospecting lists (2 September 2026: 13 prospecting contacts were
        # found counted as listeners), and racing the checkout that is still
        # writing a brand-new contact.
        cs = [contact("b@acme.example"),
              contact("sam+test@gmail.com"),
              contact("x@company.example"),
              contact("c@gmail.com", clay_enriched="false"),
              contact("d@gmail.com", hs_object_source_detail_1="Prospecting import 0217"),
              contact("e@gmail.com", created="2026-10-02T14:50:00Z"),
              contact("", created="2026-10-01T10:00:00Z")]
        picked, skipped = S.select_targets(cs, S.new_ledger(), NOW)
        self.assertEqual(picked, [])
        self.assertEqual(dict(skipped), {"business": 1, "test-address": 2, "already-enriched": 1,
                                         "prospecting-import": 1, "too-new": 1, "no-email": 1})

    def test_ledger_blocks_done_pending_and_recent_errors_but_retries_old_errors(self):
        # GUARDS: buying the same person twice after a run dies mid-wait, and hammering
        # Clay with a row it just failed on.
        led = S.new_ledger()
        led["contacts"]["done@gmail.com"] = {"state": "done"}
        led["contacts"]["pend@gmail.com"] = {"state": "pending"}
        led["contacts"]["err@gmail.com"] = {"state": "clay-error", "retryAfter": "2026-10-05T00:00:00Z"}
        led["contacts"]["old@gmail.com"] = {"state": "clay-error", "retryAfter": "2026-10-01T00:00:00Z"}
        cs = [contact(e) for e in ("done@gmail.com", "pend@gmail.com", "err@gmail.com", "old@gmail.com")]
        picked, skipped = S.select_targets(cs, led, NOW)
        self.assertEqual([S.prop(c, "email") for c in picked], ["old@gmail.com"])
        self.assertEqual(dict(skipped), {"in-ledger": 2, "error-cooldown": 1})

    def test_oldest_first_and_capped(self):
        # GUARDS: a burst of signups draining the shared credit pool in one run, and
        # the oldest lead waiting longest.
        cs = [contact("new@gmail.com", created="2026-10-01T12:00:00Z"),
              contact("old@gmail.com", created="2026-09-20T12:00:00Z"),
              contact("mid@gmail.com", created="2026-09-25T12:00:00Z")]
        picked, skipped = S.select_targets(cs, S.new_ledger(), NOW, max_per_tick=2)
        self.assertEqual([S.prop(c, "email") for c in picked], ["old@gmail.com", "mid@gmail.com"])
        self.assertEqual(dict(skipped), {"capped": 1})

    def test_duplicate_addresses_counted_once(self):
        # GUARDS: paying twice for one address that differs only in capitals.
        picked, skipped = S.select_targets([contact("a@gmail.com"), contact("A@gmail.com", id="2")], S.new_ledger(), NOW)
        self.assertEqual(len(picked), 1)
        self.assertEqual(dict(skipped), {"duplicate": 1})

    def test_search_floor_is_backfill_cutoff_then_rolling_90_days(self):
        # GUARDS: re-buying the contacts the one-time backfill deliberately left for a
        # manual retry, and a search window that grows forever.
        self.assertEqual(S.search_floor(NOW), "2026-09-02T00:00:00Z")
        later = datetime.datetime(2027, 3, 1, tzinfo=datetime.timezone.utc)
        self.assertEqual(S.search_floor(later), "2026-12-01T00:00:00Z")
        f = S.search_filters(NOW)
        self.assertEqual([x["propertyName"] for x in f], ["createdate", "clay_enriched"])
        self.assertEqual(f[1]["operator"], "NOT_HAS_PROPERTY")

    def test_intake_rows(self):
        # GUARDS: Clay being sent a capitalised address it treats as a different person.
        rows = S.intake_rows([contact("A@Gmail.com", firstname="Al", lastname="", country="US")])
        self.assertEqual(rows, [("a@gmail.com", "Al", "", "US")])


if __name__ == "__main__":
    unittest.main()
