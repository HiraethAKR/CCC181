\# Week 3 Usability Test — Expect The Unexpected



\*\*Tester profile:\*\* Matches the multi-account student / casual mobile user persona from Week 1 (tested without assistance while thinking aloud).



\## 10a. Task Results



\### Task 1: "You just signed up for a 7-day free trial. Log it in the app."

\- \*\*Completed:\*\* Yes

\- \*\*Time taken:\*\* \~25 seconds

\- \*\*Observations \& quotes:\*\* The tester immediately spotted the quick preset buttons at the top of `/add`, clicked `Canva Pro (₱800)`, filled in the email and end date, and submitted without issues.

\- \*\*Persona rules check:\*\*

&#x20; - \*Held up:\* Keeping the form to 5 plain inputs with no financial jargon allowed them to fill it out without confusion.



\### Task 2: "How many days are left on your trial? How many trials are expiring sooner, and what is your trial number?"

\- \*\*Completed:\*\* Yes

\- \*\*Time taken:\*\* \~5 seconds

\- \*\*Observations \& quotes:\*\* Right after submitting Task 1, the tester landed on `/trial/4` and immediately read out the trial number (`Trial #4`), the large bold countdown, and the position text at the bottom.

\- \*\*Persona rules check:\*\*

&#x20; - \*Held up:\* Making the remaining days and peso charge the largest text on \*\*Trial Watch\*\*, alongside a text status badge (`Active`), made the deadline obvious within 5 seconds.



\### Task 3: "Pretend you are managing the household trials. Flag the next urgent trial as warned, and then mark it as canceled."

\- \*\*Completed:\*\* Yes

\- \*\*Time taken:\*\* \~18 seconds

\- \*\*Observations \& quotes:\*\* The tester clicked `Watchdog` in the top navbar, used `Warn next urgent (#1 Canva Pro)` above the table, and then clicked `Canceled`. However, at 375 px mobile width, the 7-column table pushed the price, days remaining, status badge, and row action buttons off the right edge of the screen.

\- \*\*Persona rules check:\*\*

&#x20; - \*Held up:\* Sorting soonest-expiring trials to the top and placing `Warn next urgent` above the table worked well.

&#x20; - \*Broke / needed work:\* On 375 px mobile width, the wide 7-column table cut off the right side of the rows and the table caption, violating Lina's rule that mobile screens must show everything clearly at 375 px without cut-off controls.



\---



\## 10b. One Improvement Made



\- \*\*Problem:\*\* At 375 px phone width on `/dashboard`, rendering all 7 columns (`#`, `App \& Account`, `Category`, `Price`, `Ends / Left`, `Status`, `Actions`) side-by-side pushed the price, days remaining, status badge, and row action buttons off the right edge of the viewport and chopped off the table caption mid-word.

\- \*\*Fix:\*\* Updated `templates/dashboard.html` with Bootstrap's `d-none d-md-table-cell` and `d-md-none` utilities so desktop displays all 7 columns while mobile collapses `Category`, `Price`, `Ends / Left`, and `Status` neatly into the `App \& Account` column right next to stacked action buttons. Also updated quick presets on `/add` to auto-fill a 7-day trial end date.



| Before | After |

| --- | --- |

| !\[Before mobile dashboard fix 1](screenshots/dashboard-Phone-1\_fix-before.png)<br>!\[Before mobile dashboard fix 2](screenshots/dashboard-Phone-2\_fix-before.png) | !\[After mobile dashboard fix 1](screenshots/dashboard-Phone-1\_fix-after.png)<br>!\[After mobile dashboard fix 2](screenshots/dashboard-Phone-2\_fix-after.png.png) |	

