# Week 3 Self-Review — Expect The Unexpected

## Screen 1: Log Trial (`/add`)

- **Works well:** The form only asks for five straightforward fields (app name, account email, category, price, end date) stacked vertically, which follows Lina's rule to keep inputs minimal and readable at 375 px without financial jargon.
- **Problem:** (*Error prevention*) In the initial wireframe, the "Trial End Date" input had no helper text or restriction, so Lina could accidentally type today's date or forget whether she is entering the *start* date or the *end* date of the trial.
- **Change:** Added clear helper text right under the date field ("Pick the day the free trial ends and starts charging") and added quick-preset buttons for common apps so users make fewer typing mistakes.

## Screen 2: Trial Watch (`/trial/<id>`)

- **Works well:** Putting the remaining days ("2 DAYS LEFT") and the exact peso charge ("₱800") in large text at the top directly counters Lina's assumption that free trials end automatically on their own.
- **Problem:** (*Visibility of status*) Relying only on a small colored badge at the bottom of the card made it easy to miss when Bea flagged a trial as "Warned" from the dashboard.
- **Change:** Moved the text status badge directly underneath the days-left counter and added a clear sentence ("Next to charge!" or "X trials expiring sooner") inside the live-updating area.

## Screen 3: Watchdog Dashboard (`/dashboard`)

- **Works well:** Showing the exact `account_email` right underneath the app name on every row solves Bea's multi-account switching problem, and sorting by soonest expiry puts urgent trials at the top.
- **Problem:** (*Recognition rather than recall / Consistency*) On the 375 px phone wireframe, putting three action buttons ("Warn", "Canceled", "Charged") side-by-side inside a wide table made the buttons cramped and hard to tap accurately.
- **Change:** Wrapped the table in a responsive horizontal scroll container (`table-responsive`), stacked/spaced the action buttons cleanly, and placed the single "Warn Next Urgent" button right at the top above the table so the most common action is always one tap away.