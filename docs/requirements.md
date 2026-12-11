# Expect The Unexpected requirements

**Setting:** Personal and household free-trial and subscription tracking (students and home phone users with GCash, Maya or card auto-debit)
**People who log trials:** Lina, the casual mobile user. See [docs/week3/personas.md](week3/personas.md)
**People who watch and manage them:** Bea, the multi-account student and household watchdog. See [docs/week3/personas.md](week3/personas.md)

**Problem statement:** A student or phone user who starts free trials on several email accounts needs a way to see which trial charges next, how much, and which account holds it, because billing emails arrive late or get buried and the money is already gone.

## Functional requirements

| ID | Requirement | Priority | Stores data? | Status |
| --- | --- | --- | --- | --- |
| FR-01 | A user can log a free trial with app name, account email, category, price after trial, and end date. | Must | **Yes** | Built (Week 3) |
| FR-02 ★ | A user can see the account email next to every trial, so they know which login holds it. | Must | **Yes** | Built (Week 3) |
| FR-03 | A user can see one trial's days left, the peso amount and charge date, its status in words, and how many trials expire sooner. | Must | **Yes** | Built (Week 3) |
| FR-04 | A watchdog can see all active and warned trials sorted by soonest end date. | Must | **Yes** | Built (Week 3) |
| FR-05 | A watchdog can filter the dashboard by category. | Should | **Yes** | Built (Week 3) |
| FR-06 ★ | A watchdog can flag a trial as warned, or flag the next urgent trial in one click. | Must | **Yes** | Built (Week 3) |
| FR-07 | A user can mark a trial as canceled, and it stays on record. | Must | **Yes** | Built (Week 3) |
| FR-08 ★ | A watchdog can mark a trial as charged when the money was already taken. | Must | **Yes** | Built (Week 3) |
| FR-09 ★ | A watchdog can see total amount at risk and total amount saved from canceled trials. | Could | No (computed from FR-01 data) | Built (Week 3) |
| FR-10 | A user can pick a quick preset (Canva, Spotify, Bible app) to fill in the form. | Should | No | Built (Week 3) |
| FR-11 | A watchdog can permanently delete a trial that was logged by mistake, as long as it is still active or warned. | Should | **Yes** | Built (Week 4) |
| FR-12 | A watchdog can add, rename and switch off categories. | Should | **Yes** | Built (Week 4) |
| FR-13 ★ | A user can record how the trial would be paid (GCash, Maya, card, other). | Must | **Yes** | Built (Week 4) |
| FR-14 | A trial's status on Trial Watch updates within 10 seconds when the watchdog changes it. | Must | No | Built (Week 3) |
| FR-15 | A user can get an in-app reminder 3 days and 1 day before a trial ends. | Should | No (computed from end_date) | Later |
| FR-16 | A watchdog can see a daily summary, a per-category summary, and a saved-versus-charged report by category and payment method. | Should | No (computed from FR-01 data) | Built (Week 6) |
| FR-17 | Other programs can log, read, change status of and delete trials through a documented JSON API. | Should | **Yes** | Built (Week 6) |

★ = specific to a free-trial tracker.

## Non-functional requirements

| ID | Requirement | Category | Priority |
| --- | --- | --- | --- |
| NFR-01 | No trial is lost when Flask or the database restarts. | Reliability | Must |
| NFR-02 | One email is one account: logging two trials with the same email, in any capital letters, creates one user row. | Data integrity | Must |
| NFR-03 | The database rejects a price of 0 or less, a payment method other than gcash, maya, card or other, and a status other than active, warned, canceled or charged, even if Flask is skipped. | Data integrity | Must |
| NFR-04 | The dashboard loads in under 2 seconds on 4G mobile data. | Performance | Should |
| NFR-05 | Every screen scores 90 or higher in the accessibility check. | Accessibility | Must |
| NFR-06 | Text is at least 16px and buttons are at least 44 x 44 px at 375 px width. | Accessibility | Must |
| NFR-07 | No password or secret key is stored in the repository. | Security | Must |

## MVP

**MVP:** FR-01, FR-02, FR-03, FR-04, FR-06, FR-07, FR-08, FR-13, FR-14, with NFR-01, NFR-02, NFR-03, NFR-05, NFR-07.

This is the smallest version that still solves the problem: a user can log a trial with its account email and payment method, see which one charges next and how much, flag it, and cancel it, and data is preserved between restarts.

## Out of scope

- **Gmail inbox scanning and GCash/Maya linking:** Reading inboxes and e-wallets means holding users' logins and private data, which raises RA 10173 privacy risks that a solo project can't handle.
- **Cancelling on the other company's behalf:** Companies like Canva and Google Play don't offer an open API that lets another app cancel a user's subscription.
- **SMS or email reminders:** paid gateways are outside the zero-cost constraint. In-app reminders (FR-15) come later.
- **Native Android app:** the web app already works on phones and laptops.

## Feedback from a real person

| Who (role only, no full name) | What they said | What I changed |
| --- | --- | --- |
| User with 500 throwaway accounts | Said FR-01, FR-02 (seeing the email), and FR-04 (sorted by soonest end date) matter most to her. Pointed out that besides forgetting which Gmail holds a trial, she also forgets whether it is connected to her GCash, Maya, or debit card, and asked for a way to delete a trial if she makes a typo while logging it. | FR-11 (delete) and FR-13 (payment method) were already in my draft, and her comments confirmed both. Moved **FR-13** from Should to **Must** and added it to the MVP, since the second person asked for it too. |
| Regular Guy | Said FR-01, FR-03 (seeing days left and price in plain words), and FR-07 (marking canceled) matter most. Said they like the quick presets (FR-10) so they won't have to type much, and also wants to see which wallet a trial is going to deduct from. | Kept **FR-10** as Should. Same change as above: **FR-13** is now a Must, because he also wants to see which wallet will be charged. |