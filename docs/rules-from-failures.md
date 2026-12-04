# Every rule came from a real case

Name Tag was not designed up front and then built. It was built, run against real contacts, and corrected every time it got something wrong, usually the same day. This is that log, oldest first. Customer details are left out; the dates, the counts and the rules are real.

Rules marked **(in code)** are enforced by the program itself. The rest live in written instructions or in the Clay workflow's settings.

---

**Early September. A company's own domain listed as webmail.**
A cable company's corporate domain, as opposed to its consumer one, sat briefly in the list of personal email domains. Six of its employees were looked up as private individuals and added to a mailing-list audience.
*Rule now:* the domain is out of the list, with a note saying why, and a personal domain is matched exactly, never by resemblance **(in code)**.

**1 September. The data provider blocked some rows.**
In the one-time backfill of the CRM, about 2% of rows came back blocked by the provider rather than found or missed.
*Rule now:* a blocked row is treated as an error, not a miss, and left for a manual retry. The scheduled job never reaches back past the backfill, so it does not buy those rows again every day **(in code)**.

**1 September. Clay's own defaults failed whole rows.**
While the Clay workflow was being edited, every input became required by default, conditions misrouted on empty values, and the LinkedIn lookup failed a whole row whenever a contact had a first name and no surname.
*Rule now:* optional inputs are declared optional, every step emits text even when empty, a name is passed only when both parts exist, and the workflow is published before any run. These live in the workflow's settings in Clay.

**2 September. Cold prospecting lists counted as people who had signed up.**
Thirteen contacts from cold prospecting imports were found in an audience meant for people who had raised a hand, eight of them put there by the backfill.
*Rule now:* contacts from prospecting imports are recognised by their source and skipped, unless a person asks for them on purpose **(in code)**.

**Early September. A company lookup returned nothing, and no error.**
Reading companies in a batch by domain silently returned zero results.
*Rule now:* companies are found with a search, which answers properly **(in code)**.

**Early September. One bad record failed a batch of 100.**
HubSpot rejects a batch update as a unit, so one invalid record kept 99 good ones from being written.
*Rule now:* when a batch fails, the records are written one at a time, and each failure is reported on its own **(in code)**.

**4 to 12 September. The checkout wiped what Name Tag had written.**
The registration site's checkout overwrote the company and job title with whatever a buyer typed, blanks included. Five contacts lost the profile Name Tag had found, each to the minute of a purchase.
*Rule now:* the checkout only writes the fields a buyer actually filled in, and never the email address. The fix is in the registration site's own code. The five were restored **(in code, in the registration site)**.

**1 October. A merge lost webinar history.**
Merging duplicate records after a webinar kept one record's values, and five of eight survivors lost their count of earlier webinars attended.
*Rule then:* save the counts and restore them after the merge. *Rule now:* records are never merged at all (see 14 October) **(in code)**.

**2 October. Clay's command-line tool stopped working.**
Once its version fell behind, the tool refused every command, which would have stopped an unattended job.
*Rule now:* the scheduled job talks to Clay's public API with a key, and the command-line tool is kept for editing the workflow by hand **(in code)**.

**2 October. "Independent" came back with an unrelated organisation's domain.**
In the first test run, Clay paired the employer "Independent" with a regional organisation's web address, which would have tied a freelancer to a company they never worked for.
*Rule now:* 25 employer names that are not organisations, such as "Self-employed", "Stealth startup", "Retired" and "Open to work", are never linked to or created as a company, and the domain is withheld from the step that writes, so the two steps cannot disagree **(in code)**.

**3 October. The first scheduled runs could not read the credit balance.**
The key for Clay's API was not in the job's environment.
*Rule now:* the job loads its keys before it starts, and the credit check reports a failure without stopping the run, because the balance is a guard, not a dependency **(in code)**.

**8 October. Old addresses made known people look new.**
Looking contacts up by email also matches secondary addresses, and HubSpot files the answer under the primary one. Three people whose old address had become a secondary were taken for new contacts and sent to Clay.
*Rule now:* each answer is matched back to the address that was asked for, and a primary match always wins **(in code)**.

**3 to 14 October. A second email address sent purchases to the wrong record.**
Name Tag added the work address it found as a second email on the personal record. When the person later bought or registered with the work address, HubSpot filed it on the personal record: the welcome and the roster used one address while the receipt went to the other.
*Rule now:* the work address is stored as information, never as a second email. The 40 that had been added were removed the same day, with a receipt for each **(in code)**.

**14 October. Three pairs folded into one.**
A cleanup tool deleted the newer of two records for the same person and added its address to the older one. Folding a pair collapses two relationships into one send address.
*Rule now:* one person on two records stays two records, linked as "Same person". The three were restored that afternoon, 77 rebuilt records were linked, the fold tool was deleted, and merges are refused **(in code)**.

**14 October. "High confidence", wrong person.**
A rebuilt record was sent to Clay, which answered "high confidence, found from the email address" with a different person whose first and last names were the customer's, swapped.
*Rule now:* the name check. Clay's answer must name the person on the record, first with first and last with last, before anything is written. A swap fails on purpose. Tuned against the first 98 matches, it withheld 15, all wrong or doubtful: 13 bot signups with gibberish names, the stranger and one swap **(in code)**.

**14 October. A father and son with the same first name.**
Two records with the same name belonged to a father and his son, each with his own LinkedIn profile.
*Rule now:* two different LinkedIn profiles block a link, whatever the names say **(in code)**.

**14 October. No way to connect a later work record.**
With second addresses switched off, a person who later signed up with their work address got a new record that nothing connected to the first.
*Rule now:* every run checks earlier profiles again, at most once a day each, and links the work record when it appears. A version for the whole CRM followed two days later **(in code)**.

**October. Deleted bot signups.**
Bot signups were deleted from the CRM, which left their entries pointing at nothing.
*Rule now:* an address that is no longer anyone's primary is marked as gone and never looked at again **(in code)**.

**16 October. Signups with no name could never be linked.**
The second business's newsletter signups carry no name, so a rule that needs two matching names could never link them.
*Rule now:* each business has its own link rule. The second one also links when one record's work address is exactly the other's address and the names do not conflict **(in code)**.

**17 to 19 October. Every run failed for three days.**
A safety change made every script name the business it works for. The scheduled job chose its business, but never passed that choice on to the steps it starts, so every run failed at the same step: 23 failures, each followed by an error summary to me.
*Rule now:* every step the job starts is told the business explicitly, and a test checks every one of them, including a real launch of the step that failed **(in code)**.
