# Week 3 Report — Expect The Unexpected

## Title details

- **App name:** Expect The Unexpected
- **Setting:** Personal & household subscription tracking
- **Student name:** Senica, Brent Jehu
- **Student ID:** 2024-1714
- **Section:** CS3B
- **Date:** 2026-12-02
- **Pull Request:** `https://github.com/HiraethAKR/CCC181/pull/<PR-number>`

## Personas

Full details: [docs/week3/personas.md](personas.md)

1. **Lina, the Casual Mobile User (Trial User):**
   - *Quote:* `"I thought it was just going to automatically end after the free trial. (Translated)"`
   - *Top tasks:* Log a newly started free trial (`/add`, `FR-01`, `FR-03`), check remaining days and charge warning on **Trial Watch** (`/trial/<id>`, `FR-02`), and mark a trial as canceled (`FR-02`).
2. **Bea, the Multi-Account Student & Household Watchdog (Dashboard Manager):**
   - *Quote:* `"****, 800 was charged without any notice... They only emailed after they took my savings."`
   - *Top tasks:* View all active trials sorted by soonest expiry date (`/dashboard`, `FR-02`), filter by category (`FR-02`), flag urgent trials or mark them canceled/charged in one click (`FR-02`), and monitor total peso risk (`FR-02 / FR-04`).

## Screens

### 1. Log Trial (`/add`)
Used by **Lina** (on mobile) and **Bea** (on laptop) to log a new free trial with its account email, price, and end date using quick presets (**FR-01, FR-03**).

| Phone (375 px) | Laptop |
| --- | --- |
| ![Log Trial on a phone](screenshots/add-phone.png) | ![Log Trial on a laptop](screenshots/add-laptop.png) |

### 2. Trial Watch (`/trial/<id>`)
Used by **Lina** and **Bea** to check a single trial's countdown, peso amount at risk, status badge, and urgency rank, with live 10-second polling and a cancel button (**FR-02**).

| Phone (375 px) | Laptop |
| --- | --- |
| ![Trial Watch on a phone](screenshots/trial-phone.png) | ![Trial Watch on a laptop](screenshots/trial-laptop.png) |

### 3. Watchdog Dashboard (`/dashboard`)
Used by **Bea** to monitor all active and warned trials sorted by soonest expiry, filter by category, check total peso risk, and trigger one-click status updates (**FR-02, FR-04**).

| Phone (375 px) | Laptop |
| --- | --- |
| ![Watchdog Dashboard on a phone](screenshots/dashboard-phone.png) | ![Watchdog Dashboard on a laptop](screenshots/dashboard-laptop.png) |

## Design decisions

1. **Displaying `account_email` directly underneath every app name on the dashboard and Trial Watch:** Made because the 3rd-year student in my Week 1 interview lost ₱800+ on Canva after switching between multiple Gmail accounts and forgetting which login held the active trial.
2. **Making the days-left countdown and peso charge (`Will charge ₱800 on 2026-12-04`) the largest text on Trial Watch:** Made because my Week 1 observation showed that less media-literate mobile users often assume free trials automatically end on their own unless the upcoming deduction is stated bluntly.
3. **Placing the `Warn next urgent` button right above the Watchdog table and auto-filling a 7-day end date on quick presets:** Made from self-review and usability testing so the most common actions take one click without mental date math or hunting through wide table columns on mobile.

## Self-review

Full review: [docs/week3/feedback.md](feedback.md)

- **Missing account email on initial wireframes:** The generated wireframes omitted the `account_email` column and input, which broke Bea's core multi-account requirement. I added `account_email` as a required validated input on `/add` and displayed it on every row of `/dashboard` and on `/trial/<id>`.
- **Overly complex Analytics charts & redundant duration fields:** Initial wireframes included line/pie charts and both `Trial Duration` and `Renewal Date` inputs, violating Lina's low-complexity rule. I replaced the chart view with the focused single-trial **Trial Watch** screen and kept only a single `Trial end date` picker with helper text.
- **Out-of-scope SMS settings & inconsistent navigation:** Removed out-of-scope SMS toggles and unified desktop/mobile navigation into a single collapsible Bootstrap top navbar.

## Accessibility

Full details: [docs/week3/accessibility.md](accessibility.md)

- **Lighthouse Mobile Accessibility Scores:**
  - **Log Trial (`/add`):** 100 / 100
  - **Trial Watch (`/trial/1`):** 100 / 100
  - **Watchdog Dashboard (`/dashboard`):** 100 / 100
- **Most important issue fixed:** Small mobile buttons (`.btn-sm` on quick presets and table action buttons) initially rendered at `38px` height, below the 44 × 44 px touch-target guideline for Lina's mobile persona. I updated `static/css/style.css` to enforce a `44px` minimum width and height across all buttons and added unique `aria-label` descriptions (`Mark trial 1 (Canva Pro) as canceled`) so screen readers can distinguish row actions.

## Usability test

Full notes: [docs/week3/usability-test.md](usability-test.md)

- **Task 1 (Log a 7-day trial):** Completed in ~25s. Tester used the quick preset button easily but paused to calculate the date 7 days from today for the `Trial end date` field.
- **Task 2 (Check countdown, position, and trial number):** Completed in ~5s. Tester immediately read out the trial number, days left, and how many trials were expiring sooner.
- **Task 3 (Flag next urgent trial and mark canceled on Watchdog):** Completed in ~12s. Tester used `Warn next urgent` at the top and clicked `Canceled` without hesitation.
- **One improvement made:** Updated the quick-preset buttons on `/add` to automatically fill `Trial end date` to 7 days from today (`YYYY-MM-DD`) and display helper text confirming the auto-filled date.

| Before | After |
| --- | --- |
| ![Before preset date fix](screenshots/fix-before.png) | ![After preset date fix](screenshots/fix-after.png) |

## Reflection

The hardest part this week was adapting the three-screen queue architecture to a subscription tracker while keeping the interface plain, accessible, and tied to my Week 1 interview findings rather than generic SaaS dashboards. When the data moves from an in-memory Python list (`TRIALS`) to PostgreSQL in Week 4, I will persist trial creation timestamps and user account groupings so logged trials survive server restarts and can track historical canceled savings accurately over time.

## Declaration

- Used an AI coding assistant (Gemini) for guidance on structuring Flask routes as well as quick translation of the interview logs recorded. All interview data, personas, usability testing, screenshots, and final verification were performed by me, no decision was made by the AI, and its output was only used as a basis and or a guide.