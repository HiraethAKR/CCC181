# Week 3 Report — Expect The Unexpected

## Title details

- **App name:** Expect The Unexpected
- **Setting:** Personal & household subscription tracking
- **Student name:** Senica, Brent Jehu
- **Student ID:** 2024-1714
- **Section:** CS3B
- **Date:** 2026-12-02
- **Pull Request:** https://github.com/HiraethAKR/CCC181/pull/2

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
| ![Log Trial on a phone (top)](screenshots/add-Phone-1.png)<br>![Log Trial on a phone (bottom)](screenshots/add-Phone-2.png) | ![Log Trial on a Desktop](screenshots/add-Desktop.png) |

### 2. Trial Watch (`/trial/<id>`)
Used by **Lina** and **Bea** to check a single trial's countdown, peso amount at risk, status badge, and urgency rank, with live 10-second polling and a cancel button (**FR-02**).

| Phone (375 px) | Laptop |
| --- | --- |
| ![Trial Watch on a phone](screenshots/trial-Phone.png) | ![Trial Watch on a Desktop](screenshots/trial-Desktop.png) |

### 3. Watchdog Dashboard (`/dashboard`)
Used by **Bea** to monitor all active and warned trials sorted by soonest expiry, filter by category, check total peso risk, and trigger one-click status updates (**FR-02, FR-04**).

| Phone (375 px) | Laptop |
| --- | --- |
| ![Watchdog Dashboard on a phone (top)](screenshots/dashboard-Phone-1_fix-after.png)<br>![Watchdog Dashboard on a phone (bottom)](screenshots/dashboard-Phone-2_fix-after.png.png) | ![Watchdog Dashboard on a Desktop](screenshots/dashboard-Desktop.png) |

## Design decisions

1. **Displaying `account_email` directly underneath every app name on the dashboard and Trial Watch:** Made because the 3rd-year student in my Week 1 interview lost ₱800+ on Canva after switching between multiple Gmail accounts and forgetting which login held the active trial.
2. **Making the days-left countdown and peso charge (`Will charge ₱800 on 2026-12-04`) the largest text on Trial Watch:** Made because my Week 1 observation showed that less media-literate mobile users often assume free trials automatically end on their own unless the upcoming deduction is stated bluntly.
3. **Placing the `Warn next urgent` button right above the Watchdog table and collapsing secondary table columns into a mobile summary at 375 px:** Made from self-review and usability testing so the most common actions take one click without having the Price, Status, and Action buttons cut off on a narrow phone screen.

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

- **Task 1 (Log a 7-day trial):** Completed in ~25s. Tester used the quick preset button and logged the trial cleanly.
- **Task 2 (Check countdown, position, and trial number):** Completed in ~5s. Tester immediately read out the trial number, days left, and how many trials were expiring sooner.
- **Task 3 (Flag next urgent trial and mark canceled on Watchdog):** Completed in ~18s. On 375 px mobile width, the 7-column table pushed Price, Days Left, Status, and row Action buttons off the right edge of the screen and cut off the table caption.
- **One improvement made:** Used Bootstrap responsive visibility (`d-none d-md-table-cell` and `d-md-none`) in `templates/dashboard.html` so desktop keeps all 7 columns while 375 px mobile displays a compact summary (`₱800 · Design · 2 days left · Status`) inside the `App & Account` cell alongside full-width action buttons—preventing any cut-off text or hidden buttons. Also auto-filled a 7-day end date when clicking quick presets on `/add`.

| Before (375 px cut-off table) | After (375 px responsive table) |
| --- | --- |
| ![Before mobile dashboard fix 1](screenshots/dashboard-Phone-1_fix-before.png)<br>![Before mobile dashboard fix 2](screenshots/dashboard-Phone-2_fix-before.png) | ![After mobile dashboard fix 1](screenshots/dashboard-Phone-1_fix-after.png)<br>![After mobile dashboard fix 2](screenshots/dashboard-Phone-2_fix-after.png.png) |

## Reflection

The hardest part this week was adapting the three-screen queue architecture to a subscription tracker while keeping the interface plain, accessible, and tied to my Week 1 interview findings rather than generic SaaS dashboards. When the data moves from an in-memory Python list (`TRIALS`) to PostgreSQL in Week 4, I will persist trial creation timestamps and user account groupings so logged trials survive server restarts and can track historical canceled savings accurately over time.

## Declaration

- Used an AI coding assistant (Gemini) for guidance on structuring Flask routes as well as quick translation of the interview logs recorded. All interview data, personas, usability testing, screenshots, and final verification were performed by me, no decision was made by the AI, and its output was only used as a basis and or a guide.