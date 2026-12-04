# How Name Tag works

The detail behind [the overview](../README.md): one scheduled run, step by step, then the rules it applies and the guards around them.

## One run

A scheduler on a Mac starts the job at 07:50, 09:00, 10:10, 11:20, 12:30, 13:40, 14:50 and 16:00, each about 20 minutes before a Front Desk website run and never on the same minute as one. A test pins that schedule.

1. **Start safely.** Any unknown option stops the job. It reads its settings, and anything unreadable or unrecognised falls back to test mode. It takes a lock, so if a run is still going, the new one steps aside.
2. **Check the credits.** It reads the Clay credit balance. A failure here is reported but does not stop the run.
3. **Collect what Clay had not finished.** A Clay run still going from an earlier run is collected now. One unfinished after 24 hours is abandoned and its contacts retried a day later.
4. **Resolve every finished run** that has not been resolved in the current mode:
   - Read the contacts from HubSpot again, by primary address only, because the contact as it stands now decides which fields are empty. An address that is no longer anyone's primary is marked as gone.
   - Find which employer companies already exist.
   - Apply the company policy, and withhold the domain wherever the policy says no, so the step that writes cannot act on it.
   - Run the name check on every match, and set aside any answer that names a different person.
   - Notice when the work address Clay found is already another record's primary address.
   - Write empty fields only, in batches of 100, falling back to one at a time when a batch fails.
   - Create missing employer companies and associate each person with theirs.
   - Link people found on two records, when the names agree.
5. **Check earlier profiles again.** Once a day per profile, at most 300 a run, it looks for a new record whose address is the work address it found earlier, and links the two when the names agree.
6. **Buy new lookups.** Below 100 credits it starts nothing and says so. Otherwise it searches HubSpot, picks the contacts to look up (below), marks each one pending in its ledger, starts one Clay run, and waits up to eight minutes. If Clay is still working, the next run collects it.
7. **Send a summary**, only when something happened. It refuses to send a summary without the right subject or with an empty body.
8. **Save.** The ledger is written to a temporary file and then swapped in, so a crash cannot leave it half-written. Any unexpected error sends a "blocked" summary and stops the job with a failure.

A run in test mode does everything except write to HubSpot, and its summary says what it would have done. When test mode is switched off, the runs already previewed are written from the same Clay answers, without buying them again.

## Who gets a lookup

From contacts created in the last 90 days (and never before the one-time backfill of 1 September 2026) that have never been through Clay, oldest first, it skips:

| Reason | Why |
|---|---|
| No email, or the same address twice | Nothing to look up, or paying twice |
| Our own or a test address | Never a customer |
| A business address | It already says where they work |
| Already looked up | Marked found or not found |
| From a cold prospecting import | Those people never raised a hand |
| Created under 20 minutes ago | The checkout, portal or inbox may still be writing to it |
| In the ledger, or a recent Clay error | Bought already, or wait three days before trying again |
| Over 50 this run | Bounds the credits one run can spend |

Every skip is counted under its reason, so the summary can say why nobody was picked. [The code](../excerpts/targeting.py).

## What each answer means

| Outcome | When | What is written |
|---|---|---|
| Profile written | Clay found a profile and the name check passed | Empty fields filled, the contact marked as found, the employer company linked or created |
| Profile written, and linked | As above, and the work address is another record's primary address | As above, and the two records linked as "Same person" |
| Withheld | Clay found a profile that names a different person | Nothing but "looked up", and a line in my summary |
| No match | Clay found nobody | The contact marked as looked up, not found |
| Error | Clay failed on the row | Nothing; retried after three days |

The name check compares first name with first name and last with last. Two names agree when they are equal, when one is a nickname of the other (from a table of 89), or when one starts with the other and both are at least three letters. A side with no name passes, since there is nothing to contradict. A swap fails. [The code](../excerpts/same_person.py).

## The employer company

The first rule that applies wins: not matched, no domain, a personal domain, an employer that is not an organisation (25 names such as "Self-employed" and "Open to work"), a typed company that disagrees with Clay's, or a contact that already has a company all mean no change. Otherwise the person is associated with the company if it exists, or the company is created. HubSpot ties people to companies by the domain of their primary email, which for a Gmail address is no company at all, so Name Tag makes the association itself. [The code](../excerpts/company_policy.py).

## Same person, two records

Name Tag never merges. A merge leaves one send address, moves deals and enrollments, can send cohort emails a second time, and cannot be undone. Instead it adds a "Same person" association in both directions and changes nothing else on either record.

It links on its own only when nothing blocks it: the two records must be different records, the names must match under that business's rule, and two different LinkedIn profiles always block. Anything else becomes a line in my summary for a person to decide. Each link is written to a receipt before it is made, checked in both directions afterwards, and can be undone.

## Guards

- Test mode is the default, and a bad setting falls back to it.
- Unknown options stop the job.
- Every script must be told which business it works for, with no default, and the engine's write steps check that the access token belongs to that business's account.
- One run at a time.
- The ledger marks a purchase before waiting for it, and is never left half-written.
- Fields are filled, never overwritten, and the primary email is never changed.
- Merges are refused.
- A timeout on every call to HubSpot and Clay, and patient retries when either is busy, so an unattended run cannot hang.
- Customer data stays on the machine that runs the job, outside any repository.

## What it would take to run elsewhere

A HubSpot private app with access to contacts, companies and associations; three custom contact properties (looked up, when, and the work email); a Clay workflow that takes an email, a name and a country and returns 14 fields; and a Gmail account to send the summary from. The Clay workflow lives in Clay and cannot be exported from code, so it would have to be rebuilt. The code itself is Python's standard library only.
