"""Who gets a Clay credit right now?

Excerpt from Name Tag's production code (sweep_lib.py, with three helpers from
hubspot_lib.py inlined). Lightly edited for publication: our own domains and
test-address markers are replaced with example values, the personal-domain list
is trimmed from 60 domains to the common ones, and the prospecting markers are
generic. The logic is unchanged.

Eight times a day the job searches HubSpot for recent contacts that have never
been through Clay, and this decides which of them are sent. Every contact that
is not sent is counted under a reason, so the daily summary can say why. The
clock is passed in, so the decision is the same every time it is replayed.
"""
import collections
import datetime

# Nothing created before the one-time CRM backfill of 1 September 2026 is the job's
# business: that batch marked every personal-address contact it saw.
FLOOR_ISO = "2026-09-02"
LOOKBACK_DAYS = 90          # the search window never grows past this
MIN_AGE_MINUTES = 20        # let the creating system (checkout, portal, inbox) finish its own writes
MAX_PER_TICK = 50           # bounds credits and run time per run; Clay's API takes 100 per run

# Addresses that are ours or synthetic, never a customer: never bought from Clay.
TEST_LOCAL_MARKERS = ("+test", "proof-test", "smoke-")
INTERNAL_DOMAINS = ("company.example", "company-training.example")

# Public webmail. Production lists 60, matched by exact domain: a company's own
# corporate domain once sat in this list by mistake and six of its employees were
# treated as private individuals.
PERSONAL_DOMAINS = {
    "gmail.com", "googlemail.com", "yahoo.com", "hotmail.com", "outlook.com", "live.com",
    "icloud.com", "me.com", "aol.com", "proton.me", "protonmail.com", "hey.com",
}

# Cold prospecting imports: these people never raised a hand.
PROSPECTING_IMPORT_MARKERS = ("prospecting import", "cold list")


def prop(c, k):
    """A contact's property value as a stripped string ('' when missing)."""
    return (c["properties"].get(k) or "").strip()


def is_personal(email):
    return email.split("@")[-1].lower() in PERSONAL_DOMAINS


def is_prospecting_import(source_detail):
    s = (source_detail or "").lower()
    return any(k in s for k in PROSPECTING_IMPORT_MARKERS)


def is_test_address(email):
    em = (email or "").lower()
    local, _, domain = em.partition("@")
    if domain in INTERNAL_DOMAINS:
        return True
    return any(m in local for m in TEST_LOCAL_MARKERS)


def parse_hs_date(s):
    """HubSpot's ISO timestamps ('2026-09-02T14:03:11.123Z') or epoch millis -> aware UTC datetime."""
    if s is None or s == "":
        return None
    s = str(s).strip()
    if s.isdigit():
        return datetime.datetime.fromtimestamp(int(s) / 1000, tz=datetime.timezone.utc)
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    d = datetime.datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=datetime.timezone.utc)


def search_floor(now):
    """The createdate the HubSpot search starts from: the backfill cutoff, or 90 days back,
    whichever is later. Returns an ISO instant."""
    floor = datetime.datetime.fromisoformat(FLOOR_ISO).replace(tzinfo=datetime.timezone.utc)
    rolling = now - datetime.timedelta(days=LOOKBACK_DAYS)
    return max(floor, rolling).strftime("%Y-%m-%dT%H:%M:%SZ")


def search_filters(now):
    return [{"propertyName": "createdate", "operator": "GTE", "value": search_floor(now)},
            {"propertyName": "clay_enriched", "operator": "NOT_HAS_PROPERTY"}]


def new_ledger():
    return {"version": 1, "contacts": {}, "runs": {}, "digest": {}, "lastRunAt": None}


def ledger_blocks(entry, now):
    """Why a ledger entry keeps a contact out of this run, or None when it may be selected.
    The ledger marks an address 'pending' the moment a Clay run starts, before waiting for
    the answer, so a run that dies halfway never buys the same person twice."""
    if not entry:
        return None
    state = entry.get("state")
    if state in ("pending", "done", "vanished"):
        return "in-ledger"
    if state == "clay-error":
        retry = parse_hs_date(entry.get("retryAfter"))
        if retry and retry > now:
            return "error-cooldown"
        return None
    return "in-ledger"


def select_targets(contacts, ledger, now, max_per_tick=MAX_PER_TICK):
    """Which of the searched contacts go to Clay this run, oldest first, and why the rest
    did not. Returns (targets, skipped) where skipped is a Counter of reasons."""
    skipped = collections.Counter()
    picked = []
    seen = set()
    for c in sorted(contacts, key=lambda c: prop(c, "createdate")):
        em = prop(c, "email").lower()
        if not em:
            skipped["no-email"] += 1
            continue
        if em in seen:
            skipped["duplicate"] += 1
            continue
        seen.add(em)
        if is_test_address(em):
            skipped["test-address"] += 1
            continue
        if not is_personal(em):
            skipped["business"] += 1
            continue
        if prop(c, "clay_enriched") in ("true", "false"):
            skipped["already-enriched"] += 1
            continue
        if is_prospecting_import(prop(c, "hs_object_source_detail_1")):
            skipped["prospecting-import"] += 1
            continue
        created = parse_hs_date(prop(c, "createdate"))
        if created and now - created < datetime.timedelta(minutes=MIN_AGE_MINUTES):
            skipped["too-new"] += 1
            continue
        why = ledger_blocks((ledger.get("contacts") or {}).get(em), now)
        if why:
            skipped[why] += 1
            continue
        if len(picked) >= max_per_tick:
            skipped["capped"] += 1
            continue
        picked.append(c)
    return picked, skipped


def intake_rows(targets):
    """The four columns the Clay run needs, from the contacts as they stand."""
    return [(prop(c, "email").lower(), prop(c, "firstname"), prop(c, "lastname"), prop(c, "country"))
            for c in targets]
