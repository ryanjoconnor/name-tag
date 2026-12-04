"""Is this the same person? Two questions Name Tag answers before it writes anything.

Excerpt from Name Tag's production code (link_lib.py). Lightly edited for
publication: the real people in the comments are replaced with invented ones,
and the HubSpot-specific helpers are left out. The logic is unchanged.

1. The name check (clay_name_agrees). Clay looked up a personal email address
   and answered with a profile. Does that profile name the person on our
   record? Clay's confidence grade is not an identity check.

2. The link rule (link_blockers). A personal record and a work record look
   like one person. May Name Tag link them as "Same person" on its own?
   Linking never merges: each record keeps its own address, deals and emails.
"""
import re
import unicodedata


def _norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z ]", " ", s).split())


def display_name(props):
    return " ".join(x for x in ((props.get("firstname") or "").strip(), (props.get("lastname") or "").strip()) if x)


def names_match(a_props, b_props):
    """Same first and last name after accents, case, punctuation and spacing are dropped. A
    missing name on either side is NOT a match: a bare record proves nothing."""
    a, b = _norm(display_name(a_props)), _norm(display_name(b_props))
    return bool(a) and a == b


# Short forms Clay and a buyer use for one another. Enough for the check to pass the common
# ones; anything rarer becomes a decision for a person, never a silent write.
NICKNAMES = {"will": "william", "bill": "william", "billy": "william", "mike": "michael", "dan": "daniel", "danny": "daniel",
             "bob": "robert", "rob": "robert", "bobby": "robert", "jim": "james", "jimmy": "james", "tom": "thomas", "tommy": "thomas",
             "chris": "christopher", "matt": "matthew", "dave": "david", "steve": "steven", "joe": "joseph", "joey": "joseph",
             "jen": "jennifer", "jenny": "jennifer", "liz": "elizabeth", "beth": "elizabeth", "betsy": "elizabeth", "kate": "katherine",
             "katie": "katherine", "kathy": "katherine", "alex": "alexander", "sam": "samuel", "nick": "nicholas", "tony": "anthony",
             "andy": "andrew", "drew": "andrew", "ben": "benjamin", "jon": "jonathan", "jeff": "jeffrey", "greg": "gregory",
             "rich": "richard", "rick": "richard", "dick": "richard", "ed": "edward", "ted": "edward", "eddie": "edward",
             "pat": "patrick", "ken": "kenneth", "kenny": "kenneth", "tim": "timothy", "pete": "peter", "nat": "natalie",
             "jess": "jessica", "sue": "susan", "susie": "susan", "chuck": "charles", "charlie": "charles", "ron": "ronald",
             "don": "donald", "larry": "lawrence", "jerry": "gerald", "terry": "terence", "ray": "raymond", "fred": "frederick",
             "frank": "francis", "hank": "henry", "harry": "henry", "jack": "john", "johnny": "john", "abby": "abigail",
             "becky": "rebecca", "cathy": "catherine", "debbie": "deborah", "deb": "deborah", "maggie": "margaret",
             "peggy": "margaret", "meg": "margaret", "nancy": "ann", "trish": "patricia", "tricia": "patricia", "vicky": "victoria",
             "vicki": "victoria", "gabe": "gabriel", "zach": "zachary", "josh": "joshua", "nate": "nathan", "max": "maxwell",
             "manny": "manuel", "mo": "mohammed", "ali": "alison", "stef": "stefanie", "steph": "stephanie"}


def _name_tokens(s):
    return _norm(s).split()


def _tokens_agree(a, b):
    """Some token of a names the same thing as some token of b: equal, a nickname of it, or a
    prefix of three letters or more either way (Dan / Daniel, Rosalind / Rosalind Ferris)."""
    for x in a:
        for y in b:
            cx, cy = NICKNAMES.get(x, x), NICKNAMES.get(y, y)
            if cx == cy or (len(x) >= 3 and len(y) >= 3 and (cx.startswith(cy) or cy.startswith(cx))):
                return True
    return False


def clay_name_agrees(record, clay_row):
    """Does Clay's answer name the person on the record? Clay's confidence grade is not an
    identity check (14 October 2026: a "high confidence, source email" answer for a record
    named Morgan Reid was someone else entirely, a Reid Morgan on another continent).
    Field by field: the record's first name must agree with Clay's first name and the last name
    with Clay's last name (_tokens_agree). A side with no name proves nothing and passes. A swap
    (Clay's first is the record's last and the reverse) FAILS on purpose: that is what a
    different person with the same two names looks like, and a person can accept a genuine
    swap by hand. Calibrated against the scheduled job's first 98 matches: 15 withheld, all of
    them wrong or doubtful (13 bot signups with gibberish names, the stranger, one swap).
    Returns (ok, reason)."""
    rf, rl = _name_tokens(record.get("firstname")), _name_tokens(record.get("lastname"))
    cf, cl = _name_tokens(clay_row.get("first_name")), _name_tokens(clay_row.get("last_name"))
    if not (rf or rl) or not (cf or cl):
        return True, "no name to compare"
    if rf and cf and not _tokens_agree(rf, cf):
        return False, f"first names differ ({' '.join(rf)} vs {' '.join(cf)})"
    if rl and cl and not _tokens_agree(rl, cl):
        return False, f"last names differ ({' '.join(rl)} vs {' '.join(cl)})"
    return True, "ok"


def address_match(ap, bp):
    """One record's work_email (the address Clay found, written only by this engine) is exactly
    the other record's primary address."""
    aw, bw = (ap.get("work_email") or "").strip().lower(), (bp.get("work_email") or "").strip().lower()
    ae, be = (ap.get("email") or "").strip().lower(), (bp.get("email") or "").strip().lower()
    return bool((aw and aw == be) or (bw and bw == ae))


def _no_conflict(a, b):
    """Two name parts that can be one person: they agree as in the name check (_tokens_agree), or
    one is a raw three-letter prefix of the other (Max / Maximilian, which the nickname table
    sends to Maxwell), or one is a bare initial of the other (Jason P. / Jason Pruett)."""
    if _tokens_agree(a, b):
        return True
    if any(len(x) >= 3 and len(y) >= 3 and (x.startswith(y) or y.startswith(x)) for x in a for y in b):
        return True
    return ((len(a) == 1 and len(a[0]) == 1 and any(y.startswith(a[0]) for y in b))
            or (len(b) == 1 and len(b[0]) == 1 and any(x.startswith(b[0]) for x in a)))


def names_conflict(ap, bp):
    """Both records name someone and the names disagree: first with first, last with last. A
    nickname, a three-letter prefix or an initial is not a conflict; a swap is (Doe Jane / Jane
    Doe). A side with no name does not conflict. Returns the reason, or '' when there is none.
    Used only by the 'names_or_address' rule; the Clay name check keeps clay_name_agrees."""
    af, al = _name_tokens(ap.get("firstname")), _name_tokens(ap.get("lastname"))
    bf, bl = _name_tokens(bp.get("firstname")), _name_tokens(bp.get("lastname"))
    if not (af or al) or not (bf or bl):
        return ""
    if af and bf and not _no_conflict(af, bf):
        return f"first names differ ({' '.join(af)} vs {' '.join(bf)})"
    if al and bl and not _no_conflict(al, bl):
        return f"last names differ ({' '.join(al)} vs {' '.join(bl)})"
    return ""


def link_blockers(a, b, rule="names"):
    """Reasons the engine must not link these two on its own, in plain words. Empty = link.
    a, b: {'id', 'properties'}. rule, chosen per business:
      'names'            both full names must match.
      'names_or_address' the names match, OR one record's work_email is exactly the other's
                         primary address and the names do not conflict, so a newsletter
                         signup that carries no name can still be linked.
    Two different LinkedIn profiles block under either rule."""
    out = []
    if str(a.get("id")) == str(b.get("id")):
        out.append("the same record twice")
    ap, bp = a.get("properties", {}), b.get("properties", {})
    names = f"{display_name(ap) or 'no name'} vs {display_name(bp) or 'no name'}"
    if not names_match(ap, bp):
        if rule == "names_or_address" and address_match(ap, bp):
            conflict = names_conflict(ap, bp)
            if conflict:
                out.append(conflict)
        elif rule == "names_or_address":
            out.append(f"names differ ({names}) and neither record's work email is the other's address")
        else:
            out.append(f"names differ ({names})")
    la, lb = linkedin_slug(ap.get("hs_linkedin_url")), linkedin_slug(bp.get("hs_linkedin_url"))
    if la and lb and la != lb:
        out.append(f"different LinkedIn profiles ({la} vs {lb})")
    return out


def linkedin_slug(url):
    """'https://www.linkedin.com/in/jane-doe/' -> 'jane-doe'; anything else -> ''. Two records
    naming two different profiles are two people whatever their names say (14 October 2026:
    a father and son who share a first name, on two records with two profiles)."""
    m = re.search(r"linkedin\.com/in/([^/?#]+)", (url or "").strip().lower())
    return m.group(1).strip() if m else ""
