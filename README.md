<img src="assets/hero.svg" width="100%" alt="Name Tag: turns a personal email address into a professional profile. A contact who wrote in from a Gmail address, with no company or title, gets an employer, job title, work email and LinkedIn on their HubSpot record once a name check passes, and the personal address stays primary.">

Name Tag finds out who is behind a personal email address. When someone reaches Superintelligent from Gmail, Yahoo or the like, our CRM knows a name and an inbox but not where they work. Eight times a day, Name Tag sends those new contacts to Clay, checks that each answer really is the same person, and writes their employer, job title, work email and LinkedIn onto the HubSpot record. It never overwrites what a person typed, never changes the address they chose to write from, and never merges two records.

Each run lands twenty minutes before a [Front Desk](https://github.com/ryanjoconnor/front-desk) run, so by the time a reply is drafted, Front Desk knows who it is writing to.

> **Published as a reference, not a package.** Name Tag runs in production against our HubSpot, a Clay workflow and Gmail, so it will not run as-is. The [excerpts](excerpts/) run on their own with nothing installed: `python3 -m unittest discover -s excerpts`.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/name-tag/raw/main/assets/stats-dark.svg">
  <img src="assets/stats-light.svg" alt="8 runs a day, each 20 minutes before Front Desk. 185 contacts handled since 3 October. 68% matched to a person after the name check. 51 employer companies created and linked. 82 tests, run offline." width="100%">
</picture>

<details>
<summary><b>The systems, and the rest of the numbers</b></summary>

| | |
|---|---|
| **Running since** | 3 October 2026, eight times a day: 478 scheduled runs to 4 December |
| **Systems** | HubSpot (two businesses, each with its own account), a Clay workflow (an email-to-LinkedIn lookup, a profile enrichment, a search fallback and a verified work email), and Gmail for my summary |
| **Code** | About 2,900 lines of Python on the scheduled path, 5,500 with the tools for manual batches. Standard library only. 82 tests, run offline in under a second |
| **Live record** | 185 contacts, 56 Clay runs, 124 profiles written, 51 companies created. 6 people found on two records when their profile was written, 5 more found later by the daily re-check |
| **Same engine, run by hand** | About 3,800 more contacts: two webinar registrant lists and a one-time backfill of the CRM |
| **Cost** | About 3.4 Clay credits per contact, estimated from a credit balance other work shares |

</details>

## The problem it solves

We find out which companies to talk to from the people who sign up: one person registers, then a colleague, and once enough of a company has shown up we go to the person who can buy for the team. That only works if we can see the company. Someone who signs up with a work address brings it with them. Someone who signs up with Gmail arrives as a name and an inbox, and HubSpot, which ties people to companies by the domain of their email address, cannot connect them to anyone.

The lookup is not the hard part: Clay does that. The hard part is being sure. A lookup service answers with a confidence grade, and a confidence grade is not an identity check. In its first two weeks Name Tag met a "high confidence" answer that named a stranger whose two names were the customer's, swapped; a father and son who share a first name; "Independent" paired with an unrelated organisation's domain; and a cleanup that would have sent one person's course emails to the wrong address. Every one of those is now a rule, almost all of them enforced in code: [the log](docs/rules-from-failures.md).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/name-tag/raw/main/assets/outcomes-dark.svg">
  <img src="assets/outcomes-light.svg" alt="Where every contact went, 3 October to 4 December 2026. 185 personal addresses sent to Clay. Clay found a profile for 129, no match for 53, and failed on 3, which are retried. Of the 129, 118 profiles were written to empty fields only, 6 were also linked to the person's work record, and 5 were withheld because Clay named someone else." width="100%">
</picture>

## How it works

Each run, in order:

1. **Picks who gets a lookup.** New contacts from the last 90 days with a personal address that have never been through Clay. It skips our own test signups, cold prospecting lists, anyone created in the last 20 minutes (the checkout may still be writing to them) and anyone already in its ledger, and it counts every skip under a reason. [The rules](excerpts/targeting.py).
2. **Sends them to Clay in one run**, and marks every address as pending in its ledger before it waits for the answer, so a run that dies halfway never pays for the same person twice.
3. **Checks that the answer names the person.** First name against first name, last against last, with nicknames, accents, middle names and second surnames allowed, and a swap refused on purpose: that is what a different person with the same two names looks like. Tuned on the first 98 matches, it withheld 15, and all 15 were wrong or doubtful. [The check](excerpts/same_person.py).
4. **Writes empty fields only**: employer, job title, work email, LinkedIn and location. The record is read again from HubSpot just before writing, so the contact as it stands now decides what is empty. The personal address stays the primary email.
5. **Ties the person to their employer**, creating the company when the CRM lacks it, unless the employer is "Self-employed" or the like, or the person typed a different company from the one Clay found. [The policy](excerpts/company_policy.py).
6. **Links, never merges.** When the work address Clay found is already another record's address, the two records are linked as "Same person" and both stay. Once a day it checks earlier profiles again, because a person may later buy or register with the work address.
7. **Tells me when something happened**, and stays quiet when nothing did. Anything it will not decide alone, such as two records whose names nearly match, comes to me as one line in that summary.

[The full write-up, step by step](docs/how-it-works.md).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ryanjoconnor/name-tag/raw/main/assets/linked-dark.svg">
  <img src="assets/linked-light.svg" alt="Linked, never merged. One person on a personal record and a work record, each keeping its own address, deals and emails, joined by a Same person link. Name Tag refuses to merge them: a merge leaves one send address, moves deals and enrollments, can re-send cohort emails, and cannot be undone." width="100%">
</picture>

## What it will never do

- Overwrite a field a person typed. It fills blanks only.
- Change the address someone chose to write from.
- Merge two records. Merges are refused in code, because a merge leaves one send address, moves deals and enrollments, can re-send cohort emails, and cannot be undone.
- Pay for the same person twice.
- Mix up the two businesses it serves. Each has its own HubSpot account, and every script must be told which one it is working for; there is no default.
- Write anything while it is in test mode. Test mode is the default, and a typo in its settings falls back to it: a typo must never switch writes on.

## Design choices that carry over to other systems

- **Confidence is not identity.** Check an answer against what you already know before you write it down.
- **Fill, do not overwrite.** What a person typed outranks what a lookup found.
- **Record the purchase before you wait for it.** The ledger says "pending" the moment credits are spent, so a crash cannot cause a second purchase.
- **Link, do not merge.** Two records for one person are two relationships. Connect them and let each keep its history.
- **Count every skip.** A job that silently selects nobody looks exactly like a quiet day, so every contact it passes over is counted under a reason.
- **Safe by default.** Test mode unless told otherwise, unknown options refused, and the business named on every run.

## What it feeds

[Front Desk](https://github.com/ryanjoconnor/front-desk) reads the employer and title when it drafts a reply, and a "Same person" link tells it that two addresses are one customer.

## How I built it

I am not an engineer by training. I designed Name Tag, set every rule in it and reviewed every change, and Claude Code wrote the code under that direction. It started in September 2026 inside a webinar import and became a scheduled job on 3 October. Each rule traces back to a real case: [the dated log](docs/rules-from-failures.md) has all of them.

[The excerpts](excerpts/) are lightly edited copies of the production code: real people are replaced with invented ones and our own domains with example ones. The logic is unchanged.

The graphics on this page are drawn by code as well, so they rebuild when the numbers change: [graphics/](graphics/).
