# Week 3 Personas — Expect The Unexpected

## Lina, the Casual Mobile User (Trial User)

> "I thought it was just going to automatically end after the free trial. (Translated)" *(observation)*

| | |
| --- | --- |
| **Photo or sketch** | ⛤ |
| **Age, role and background** | 48, runs a small neighborhood store right beside her house, giving her high daily screen time which is mostly spent browsing Bible apps, reading apps, and casual mobile games *(interview)*. |
| **Goals** | • Download reading apps, devotionals, and mobile games to unwind during store downtime.<br>• Keep her linked e-wallet safe from surprise charges without having to study complicated app menus.<br>• Know right away when a trial is about to cost money so she or a family member can cancel it in time. |
| **Frustrations** | • Complex app layouts are difficult to navigate, making bright "Start Free Trial" pop-ups look like normal "Continue" buttons *(interview, observation)*.<br>• Assumes free trials stop automatically once they finish instead of silently turning into recurring charges *(observation)*.<br>• Never sees buried billing emails until after money has already been deducted *(document review)*. |
| **Devices and context** | Android smartphone on home Wi-Fi or mobile data, used throughout the day at her store counter while tending to customers and relaxing between errands. |
| **Tech comfort** | **Low** — comfortable opening and installing smartphone apps, but struggles with multi-layered menus, fine print, and deceptive dark-pattern prompts *(interview)*. |
| **Accessibility needs** | Needs large, readable text (minimum 16px), high contrast, blunt plain-language labels (no financial jargon), and big tap targets so she does not misclick while using her phone at the counter. |

### Scenario

Lina is sitting at her store counter on a slow afternoon and downloads a new daily reading app. A bright "Start 7-Day Free Trial" screen pops up, and she taps straight through it to reach the content, assuming it will simply lock again after seven days. Remembering she got charged before, she opens **Expect The Unexpected** on her phone to log the trial in seconds. Later in the week, she checks **Trial Watch** to see in giant bold text how many days are left—and whether the household watchdog has flagged it as urgent—so she knows to cancel it before it touches her wallet.

### Top tasks in the app

| Task | Screen | Requirement ID |
| --- | --- | --- |
| Log a newly started free trial with app name, account email, price, and end date | Log Trial (`/add`) | FR-01 |
| Select a familiar category/preset without wrestling with complex menus | Log Trial (`/add`) | FR-03 |
| Check how many days are left and whether the trial is safe or about to charge | Trial Watch (`/trial/<id>`) | FR-02 |
| Mark a trial as canceled once it has been stopped | Trial Watch (`/trial/<id>`) | FR-02 |

### What this means for my interface

1. Because Lina struggles with complex app layouts *(interview)*, my **Log Trial** form must stay minimal—using plain labels, big inputs, and zero financial jargon.
2. Because she assumes free trials expire harmlessly on their own *(observation)*, my **Trial Watch** screen must display the remaining days and charge amount in huge, unmistakable text with status words (not just colors).
3. Because she browses on her phone between store tasks, every button on mobile width (375 px) must be large enough to tap comfortably without zooming or scrolling sideways.

---

## Bea, the Multi-Account Student & Household Watchdog (Dashboard Manager)

> "... ****, 800 was charged without any notice... They only emailed after they took my savings.)(Translated)" *(interview)*

| | |
| --- | --- |
| **Photo or sketch** | ❤ |
| **Age, role and background** | 21, 3rd-year college student surviving on a tight weekly allowance. She constantly switches across multiple Gmail accounts for school projects, design tools like Canva, and streaming apps, and also helps watch over her family's active phone trials *(interview)*. |
| **Goals** | • Track every active free trial across all her scattered email accounts—and her family's apps—on one screen.<br>• Spot which trial is expiring next and see the exact email account holding it so she can cancel before auto-debit triggers.<br>• Flag urgent trials for household members and clear out canceled entries with one click. |
| **Frustrations** | • Juggling multiple Google/Canva logins makes it easy to forget which account holds an active trial *(interview, observation)*.<br>• Billing notices arrive scattered across different inboxes, buried under promotions, or only *after* ₱800+ is already deducted *(interview, document review)*.<br>• General calendars mix renewal deadlines with school tasks and don't show the peso cost or account email used. |
| **Devices and context** | Alternates between a laptop during schoolwork sessions and an Android phone on mobile data between classes; checks the dashboard quickly at night or right after signing up for a tool. |
| **Tech comfort** | **High** — comfortable switching accounts, managing web tools, and filtering tables, though still easily blindsided by silent background renewals when busy with coursework. |
| **Accessibility needs** | Needs fast keyboard navigation on laptop, clear visual urgency when checking late at night, and responsive tables that don't break on mobile when checking between classes. |

### Scenario

Bea finishes a late-night group project on her laptop using a Canva free trial under one of her alternate school emails. Before closing her browser, she logs the trial and opens the **Watchdog Dashboard** to scan everything expiring soon—for both her own accounts and Lina's phone. Seeing Canva at the top of the list with only two days left and ₱800 on the line, she filters by category, hits **Warn Now** on Lina's upcoming Bible app trial so Lina's screen updates automatically, and clicks **Mark Canceled** once she cancels Canva—stopping silent charges before a single peso disappears.

### Top tasks in the app

| Task | Screen | Requirement ID |
| --- | --- | --- |
| View all active and warned trials ordered by soonest expiry date | Watchdog Dashboard (`/dashboard`) | FR-02 |
| Filter active trials by category (Design, Streaming, Reading/Bible, Mobile Games) | Watchdog Dashboard (`/dashboard`) | FR-02 |
| Flag the next urgent trial, mark a trial canceled, or log a missed charge in one click | Watchdog Dashboard (`/dashboard`) | FR-02 |
| See the total upcoming peso amount at risk at a glance | Watchdog Dashboard (`/dashboard`) | FR-02 / FR-04 |

### What this means for my interface

1. Because Bea loses track of which login owns a trial when switching accounts *(interview, observation)*, my **Watchdog Dashboard** must display the exact `account_email` right beside the app name and countdown on every row.
2. Because she checks trials quickly between classes or late at night, the dashboard must sort the soonest-expiring trials to the top and put the **Warn Next** / **Mark Canceled** actions within one click.
3. Because a late email notice fails once the money is already gone *(document review)*, clicking **Warn Now** or **Mark Canceled** on the dashboard must update the user's **Trial Watch** screen automatically within 10 seconds without needing a page refresh.