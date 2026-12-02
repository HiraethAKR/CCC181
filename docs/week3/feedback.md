# Week 3 Self-Review — Expect The Unexpected

## Screen 1: Dashboard & Add Trial (`Active Free Trials` — Laptop & Phone)

- **Works well:** Showing the summary totals in pesos (`₱800` projected spend, `₱1,350` saved) and highlighting the soonest renewal (`2 days (Oct 24)` with an `Expiring Soon` text badge) at the top matches Bea's rule to surface urgent deadlines immediately. Stacking the trials as clean cards on mobile keeps them readable at 375 px without crowding.
- **Problem:** (*Recognition rather than recall / Error prevention*) Neither the `Tracked Subscriptions` table nor the `Add New Free Trial` modal shows or asks for which **account email** holds each trial, which breaks Bea's #1 rule about losing track of multiple Gmail logins. The modal also asks for both `Trial Duration` and `Renewal Date`, which can confuse Lina into entering conflicting dates, and the single `Manage` button hides the main actions behind an extra click.
- **Change:** Add a required `Account Email Used` field to the **Log Trial** form and display that email right underneath the app name on every dashboard row. Drop the redundant `Trial Duration` field so users only enter the end date, and replace `Manage` with direct one-click buttons (`Warn`, `Canceled`, `Charged`) plus a link to each trial's individual countdown page.

## Screen 2: Analytics (`Analytics & Spend Projections` — Laptop & Phone)

- **Works well:** Breaking down upcoming charges by category (`Spend by Category`) helps Bea see what types of apps are draining her budget, and the mobile version stacks cleanly in a single column.
- **Problem:** (*Match with the real world / Visibility of status*) Multi-chart analytics (`Line Chart`, `Bar Chart`, `Pie Chart`, `Next 3 Months`) add clutter and financial jargon that break Lina's #1 and #2 rules for a plain, simple interface. On mobile, the `Next 3 Months` dropdown text clips (`Next 3 Montl`), `Spend by Category` shows `NA`, and there is no focused single-trial status screen telling Lina plainly that her trial will *not* end automatically.
- **Change:** Replace this chart-heavy Analytics screen in the Week 3 build with the focused **Trial Watch (`/trial/<id>`)** screen—displaying a single large countdown (`2 DAYS LEFT`), the exact peso charge and date, a text status badge (`Active / Warned / Canceled`), and one `Mark as Canceled` button. Keep total upcoming spend as a simple summary line on the dashboard instead of charts.

## Screen 3: Settings (`Settings` — Laptop & Phone)

- **Works well:** Removing payment/card details and adding the `+ ADD ANOTHER ADDRESS` button directly reflects both RA 10173 data minimization and Bea's real habit of juggling multiple email accounts, while keeping alert checkboxes easy to read.
- **Problem:** (*Consistency / Error prevention*) The wireframe still uses placeholder text (`TrialTracker`, `Alex User`) and includes an `SMS renewal alert` option even though paid SMS gateways are out of scope for our zero-cost MVP. Desktop also uses a left sidebar while mobile switches to a bottom bar, leaving no fast way to open the Add Trial form from every screen.
- **Change:** Update all branding to **Expect The Unexpected**, remove the out-of-scope SMS toggle, and replace the separate sidebar/bottom-tab layouts with one consistent collapsible top navigation bar (`Log Trial` and `Watchdog Dashboard`). Move multi-email tagging straight into the **Log Trial** form (`Account Email Used`) so users don't need a separate Settings screen just to track different accounts.