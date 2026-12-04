"""Should this person be tied to a company record?

Excerpt from Name Tag's production code (sweep_lib.py). Lightly edited for
publication: the real organisation in one comment is replaced, and the
personal-domain list is trimmed as in targeting.py. The logic is unchanged.

HubSpot ties a contact to a company by the domain of the contact's primary
email, so a person who signed up with Gmail never reaches their employer on
their own. Name Tag makes that association itself, but only when it is sure
the employer is a real organisation and nobody typed something different.
"""
import re

from targeting import PERSONAL_DOMAINS


def yes(v):
    return (v or "").strip().lower() in ("y", "yes", "true", "1")


def bucket_for(email, clay_row, merge_review_emails, mismatch_emails=frozenset()):
    """C1 work email belongs to another contact; C2 matched; C3 no match; ERR failed run;
    NM Clay's answer names a different person (the engine withheld it)."""
    m = (clay_row.get("matched") or "").lower()
    if m == "error":
        return "ERR"
    if email in mismatch_emails:
        return "NM"
    if email in merge_review_emails:
        return "C1"
    return "C2" if yes(m) else "C3"


# Employers that are not an organisation. Clay sometimes pairs them with an unrelated domain
# ("Independent" came back with a regional organisation's domain on 2 October 2026), so no
# company is linked or created.
GENERIC_EMPLOYERS = {"independent", "self-employed", "self employed", "selfemployed", "freelance", "freelancer",
                     "consultant", "stealth", "stealth startup", "stealth mode", "retired", "student", "none",
                     "n/a", "na", "unemployed", "various", "private", "personal", "home", "myself", "me",
                     "open to work", "looking for work", "between jobs"}


def generic_employer(name):
    n = re.sub(r"[^a-z0-9/ ]", "", (name or "").lower()).strip()
    return not n or n in GENERIC_EMPLOYERS


def typed_vs_clay(target, clay_row):
    """(typed company, Clay's employer) when a buyer typed one company and Clay found another;
    informational, for the summary. None when they agree or one side is blank. A LinkedIn
    match is the person, but its employer can be the previous job."""
    typed = (target.get("company") or "").strip()
    found = (clay_row.get("company_name") or "").strip()
    if not typed or not found:
        return None
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())  # noqa: E731
    if norm(typed) == norm(found) or norm(typed) in norm(found) or norm(found) in norm(typed):
        return None
    return (typed, found)


def company_plan(target, clay_row, bucket, config, existing_domains):
    """What happens to the employer company for a matched contact:
    ('associate', domain) when the company exists, ('create', domain, name) when it does not
    and creation is on, else ('skip', reason)."""
    if bucket != "C2":
        return ("skip", "not-matched")
    dom = (clay_row.get("company_domain") or "").strip().lower()
    if not dom:
        return ("skip", "no-domain")
    if dom in PERSONAL_DOMAINS:
        return ("skip", "personal-domain")
    if generic_employer(clay_row.get("company_name")):
        return ("skip", "generic-employer")
    if typed_vs_clay(target, clay_row):
        return ("skip", "employer-disagrees")
    if (target.get("associatedcompanyid") or "").strip():
        return ("skip", "has-company")
    if dom in existing_domains:
        return ("associate", dom)
    if not config.get("create_missing_companies"):
        return ("skip", "off")
    return ("create", dom, (clay_row.get("company_name") or "").strip() or dom)


# When the company plan skips for one of these reasons the step that writes to HubSpot must
# not see the domain either, or it would associate or queue the company on its own.
WITHHOLD_DOMAIN_REASONS = {"generic-employer", "employer-disagrees", "personal-domain"}


def rows_for_resolve(targets, clay_rows, config, existing_domains, merge_review_emails=frozenset()):
    """A copy of the Clay rows with the company domain blanked where the company policy says
    the employer must not be linked, so the two steps cannot disagree. Clay's own answer is
    kept exactly as it came."""
    out = []
    for em, c in clay_rows.items():
        t = targets.get(em, {})
        row = dict(c)
        bucket = bucket_for(em, c, merge_review_emails)
        plan = company_plan(t, c, bucket if bucket in ("C2", "C3", "ERR") else "C2", config, existing_domains)
        if plan[0] == "skip" and plan[1] in WITHHOLD_DOMAIN_REASONS:
            row["company_domain"] = ""
        out.append(row)
    return out
