<img src="assets/hero.svg" width="100%" alt="Name Tag: turns a personal email address into a professional profile. A contact who wrote in from a Gmail address, with no company or title, gets an employer, job title, work email and LinkedIn on their HubSpot record once a name check passes, and the personal address stays primary.">

Name Tag turns contact records in the CRM into professional digital twins when that contacts is created with a personal email address (@gmail.com et al). The twin is automatically associated with the original record while remaining distinct so we can market to the email the customer gave us permission to use, while still being able to leverage the professional profile for ICP analysis. Doing this gives a complete picture of the accounts we should be targeting. 

In doing this we discovered that executives from larger companies, including the Fortune 500, were more than 2x as likely to use their personal email than their work email. While we will continue to send marketing comms to their email of choice, we now know which accounts we can target to get larger enterprise deals going. 

## How it works

Eight times a day, Name Tag scans all inbound channels (forms, support and sales email addresses, my inbox etc) and sends those new contacts to Clay. Name Tag checks that the answer really is the same person, and fills in their employer, job title, work email and LinkedIn on the HubSpot record. 

## How it coordinates with my Front Desk agent
Name Tag runs 20 minutes before each [Front Desk](https://github.com/ryanjoconnor/front-desk) run, so by the time a reply is drafted, Front Desk knows who it's writing to.

<img src="assets/outcomes.svg" alt="Where every contact went, 3 October to 4 December 2026. Every new personal address is sent to Clay. Clay found a profile for 70% and no match for 29%; a few failed and are retried. 64% became profiles written to empty fields only, 3% were also linked to the person's work record, and 3% were withheld because Clay named someone else. Two in three came out as a professional profile." width="100%">

<br>

## Never trust a confidence score

Clay does the lookup. The hard part is being sure it found the right person, because a "high confidence" answer isn't an identity check. In its first two weeks, Name Tag ran into a stranger with the customer's two names swapped, a father and son with the same first name, and "Independent" paired with some other organization's website. Every miss like that became a rule ([the log](docs/rules-from-failures.md)), and here's how it handles the usual traps:

| The trap | How Name Tag handles it |
|---|---|
| **A stranger with the same two names, swapped** | First name has to match first name and last has to match last. A swap is refused on purpose, but nicknames, accents and middle names still pass. [The check](excerpts/same_person.py). |
| **The person already typed their company** | What a person typed always beats what Clay found. Name Tag fills empty fields only. |
| **"Self-employed" or "Independent"** | The person is never tied to a company, so "Independent" never turns into somebody else's company. [The policy](excerpts/company_policy.py). |
| **A run crashes halfway** | Every address is marked as bought before Clay answers, so nobody is ever paid for twice. |
| **A quiet day that isn't** | Every contact it skips is counted under a reason, so a job that selects nobody can't pass for a day with nothing to do. [The rules](excerpts/targeting.py). |

<br>

## Link records, never merge them

When the work address Clay finds already belongs to another record, Name Tag links the two as "Same person" and leaves both alone. A merge leaves one send address, moves deals and enrollments, can re-send course emails, and can't be undone, so merges are refused in code.

<img src="assets/linked.svg" alt="Linked, never merged. One person on a personal record and a work record, each keeping its own address, deals and emails, joined by a Same person link. Name Tag refuses to merge them: a merge leaves one send address, moves deals and enrollments, can re-send cohort emails, and cannot be undone." width="100%">

[Every step of a run](docs/how-it-works.md).

<br>

## The bottom line

A lookup tool will always give you an answer. Name Tag makes sure it's the right one before it lands in the CRM, because a wrong employer on a record is worse than a blank one.

The [excerpts](excerpts/) are lightly edited copies of the production code and run on their own: `python3 -m unittest discover -s excerpts`. Name Tag itself runs against our HubSpot, Clay and Gmail, so it won't run as-is.
