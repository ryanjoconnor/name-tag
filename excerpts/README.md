# The excerpts

Three pieces of Name Tag's production code, each with the tests that guard it. They need nothing installed: Python 3, then `python3 -m unittest discover -s excerpts -v` from the top of the repo.

| File | What it decides | Why it exists |
|---|---|---|
| [same_person.py](same_person.py) | Whether Clay's answer names the person on the record, and whether two records may be linked as one person | A "high confidence" answer named a stranger with the customer's two names swapped, and a father and son shared a first name |
| [targeting.py](targeting.py) | Who gets a Clay credit this run, and why everyone else was skipped | Credits spent on test signups and cold lists, and a run that dies halfway must never buy the same person twice |
| [company_policy.py](company_policy.py) | Whether to tie the person to an employer company, create it, or leave it alone | "Independent" came back with an unrelated organisation's domain |

## What is edited

These are copies of the production code, not rewrites. Real people in the comments and tests are replaced with invented ones (each test keeps the shape of the case it replaced: a nickname, a swap, a second surname), our own domains are replaced with `company.example`, the list of 60 personal-email domains is trimmed to the common ones, and helpers each file imports from elsewhere are inlined so it runs on its own. The logic is unchanged.

Each test says, in a `GUARDS:` comment, the failure it exists to catch.

## What is not here

Everything that touches a real system: HubSpot, the Clay workflow, the summary email, the scheduler and the ledger of real contacts. The [design write-up](../docs/how-it-works.md) covers those, and [the log](../docs/rules-from-failures.md) covers why each rule exists.
