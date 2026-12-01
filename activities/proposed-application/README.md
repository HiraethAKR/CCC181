# Proposed Application: [Expect The Unexpected]

| | |
|---|---|
| **Student name** | [Senica, Brent Jehu] |
| **Section** | [CS3B] |
| **GitHub username** | [HiraethAKR] |
| **Date submitted** | [2026-10-26] |

---

## 1. Problem Statement

> Today, we live in the digital age, and as technology evolves, so does monetization methods. One such deceptive method is the subscription model. It in itself is not really deceptive, but how companies uses them, presenting free trials before fading into the background, waiting for you to forget about it, then, a week, maybe a month later, they'll quietly sap the blood from your wallet. 

### 1.1 Background

> This quiet drain happens right on our phones and laptops. Streaming services, productivity tools, mobile apps, and the digital wallets like GCash or Maya connected to them that make auto-debiting effortless. Everyday users, especially college students on tight allowances and small business owners juggling daily expenses, are the ones who feel the sting the most when an unexpected charge hits. It is ridiculously easy to sign up for a "7-day free trial" just to finish one school project or watch one show, only for life to get busy and push the cancellation deadline completely out of sight. I stumbled into this problem firsthand after seeing how quickly a forgotten trial can silently take a bite out of a carefully budgeted week, and after hearing similar complaints from my family and those close to me, I've started to think this is a way more wide spread problem than I thought.

### 1.2 Evidence from research

> List what you actually observed or heard, from at least two interviews plus any observation or document review.

| Method | Who / where | Key finding |
|---|---|---|
| Interview | 3rd Year Student | Lost ₱800+ to Canva in a single hit because she kept switching between different accounts for schoolwork, losing track of which one held the trial. Canva only sent an email notice after the money was already deducted. |
| Interview | Sari-Sari store owner | Not as media literate as what should be the standard. While she knows how to use a smartphone, navigating apps that have complex layouts is tough for her. Her store is beside her house so her screen time takes up roughly two-thirds of her day, Mostly spent downloading Bible apps, reading apps, and mobile games. As a result. she frequently gets caught by disguised free-trial pop-ups without realizing she agreed to a recurring charge. |
| Observation | Google Meet (10-26) / Messenger call (10-30) | During a Google Meet screen-share, I watched [3rd-year student] jump between multiple Gmail and Canva accounts while hunting for the billing emails that were scattered and buried under promos, showing how easily a trial deadline slips out of sight. Over a Messenger call, I watched [Sari-Sari store owner] navigate her phone screen and tap straight through a bright "Start Free Trial" pop-up on a game, which after I told her about it, proceeded to tell me that she thought it was going to automatically end after the trial. |
| Document review | Canva billing email & e-wallet deduction notices  | Email confirmations often arrives after auto-debit had already gone through, with no early notice showing that relying on email alerts alone fails once a user is swamped by multiple accounts or isn't as media literate. |

### 1.3 Point-of-view (POV) statement

> Budget-conscious students and everyday mobile users need an unmistakable way to track active free trials and upcoming charges across their accounts, because switching emails, buried late notifications, and assuming trials end on their own make it far too easy for companies to quietly drain their wallets.

### 1.4 How might we...?

> How might we help both account-juggling students and less media-literate mobile users catch expiring free trials before they silently auto-charge their wallets?

### 1.5 Self-check

- [X] Names a real user group
- [X] States a need, not a feature
- [X] Rests on an insight from research
- [X] Is narrow enough to act on and open enough to allow different ideas

---

## 2. Target-User Profile

### 2.1 Primary persona

> Every detail should trace back to your research. Label the persona as fictional if it combines several real people.

| | |
|---|---|
| **Name, age** | Sung Jin-Woo, 21 |
| **Role / background** | A college student and casual mobile user who spends most of his day on a screen, jumping between productivity tools, cloud apps, streaming platforms, and mobile games. To stretch a tight budget, he regularly grabs "7-day" and "30-day" free trials across three or four different email accounts, linking all of them to the same GCash or Maya wallet he relies on for food, load, and daily commute. |
| **Goals** | Get what he needs out of free trials and mobile apps without paying a single unexpected peso, keep track of which accounts have active trials attached to his e-wallet, and cancel services before they turn into paid plans. |
| **Frustrations / pain points** | Companies design free trials to fade into the background once it's been activated. When you are juggling multiple logins, tapping past deceptive in-app trial prompts without reading the tiny print, It is very easy to lose track of what is active. Some apps also don't warn him upfront and only send an email or a text after the auto-debit has already taken its toll. |
| **Context of use** | High daily screen time split between an Android smartphone (on mobile data or home Wi-Fi) and a laptop. He usually starts a free trial impulsively and immediately moves on with his day. |
| **Accessibility considerations** | Needs a zero-clutter, high-contrast interface with big readable countdowns and blunt, plain-language warnings so that any user, regardless of their level of media literacy or how tired they are, can immediately spot an upcoming charge at a glance. |
| **Current workaround** | Relies on vague mental notes, relying on emails that some apps don't provide, and calendars or organizers. |

### 2.2 User groups and stakeholders

| Group | Who | Relationship to the app |
|---|---|---|
| Primary users | Students and general users juggling multiple accounts | Uses the app to log trials, track which email holds each service, and get early alerts before the user is charged. |
| Secondary users | Less media-literate, high-screentime mobile users | Uses the app to see plain warnings before accidental in-app trials auto-charge their wallet. |
| Stakeholders | Product Owner, Subscription Merchants, Payment/E-Wallet Providers, and Regulators  | Builds, hosts, regulates, and maintains the app. |

### 2.3 Organizational needs

> What does the organization that would own or run the app need? Think about mission, policies and compliance (e.g., Data Privacy Act of 2012, RA 10173), budget, existing systems and reporting.

- Basic Data Privacy (RA 10173): Even a small deployed web app must protect user accounts (emails and saved subscription lists) by hashing passwords, asking consent at sign-up, and never asking for real bank or e-wallet details.
- Free-Tier Hosting & Zero Maintenance Cost: The team running the app needs it to survive strictly on free tiers (e.g., GitHub Pages/Vercel + Supabase or local storage) with zero paid APIs.
- Conflict & Resolution: Users might wish the app automatically detected trials from their GCash or email inbox, but building that is way too complex, expensive, and risky for a small team. How to handle it: Keep the app strictly as a manual quick-logger with a 10-second entry form and pre-filled app presets (like Canva, Netflix, Spotify), keeping the build simple while still solving the problem.

---

## 3. Proposed Application

### 3.1 Concept

> [Expect the Unexpected] is a lightweight web-based free-trial and subscription countdown tracker that acts as an early alarm system for your savings. The moment Bea signs up for a 7-day trial on Canva or another app, she opens the tracker and logs it in ten seconds using quick presets—saving the app name, which email account holds it, the price, and the trial end date. Instead of burying reminders inside a cluttered calendar or waiting for a late email receipt, the app displays all active trials on one high-contrast dashboard sorted by urgency. Days before the trial converts into a paid plan, the app sends clear reminders showing the exact email account to log into and cancel.

### 3.2 Value proposition

> For students and everyday mobile users who juggle free trials across multiple accounts, [Expect the Unexpected] is a web-based subscription countdown tracker that warns you which trial is about to charge your wallet and which email account holds it before the deadline hits. Unlike mental notes, general calendar apps, or bank-linked finance trackers, it offers a 10-second manual quick-logger with zero financial logins required and simple and intuitive UI that even less media-literate users can spot at a glance.

> [Your value proposition]

### 3.3 Value Proposition Canvas

| User side | Product side |
|---|---|
| **Jobs:** [Track active free trials across 3–4 email accounts, remember when to cancel before auto-debit triggers.] | **Features:** [Quick-add form with the usual apps presets (Canva, Netflix, Spotify), "Account/Email Used" tag per trial, color-coded countdown dashboard, and early expiry reminders (3 days and 1 day before).] |
| **Pains:** [Forgetting which email holds an active trial, apps sending billing notices only after taking the money, confusing fine-print trial pop-ups, losing track of renewals inside messy standard calendars] | **Pain relievers:** [Displays the exact email/wallet tied to every trial right on the card, sends proactive pre-charge warnings instead of post-charge receipts, uses plain-language warning badges.] |
| **Gains:** [Enjoying free trials risk-free, seeing total upcoming charges in one place, and a simple layout that anyone in the household can understand immediately.] | **Gain creators:** [Turns trial sign-ups into safe and stress-free reminders, calculates how much money you save by canceling on time, and protects user privacy by never asking for bank or e-wallet logins.] |

### 3.4 Existing applications (from your application analysis)

| Existing app | What it does well | Where it falls short | How your app differs |
|---|---|---|---|
| [Google Calendar] | [Free, already installed, and lets users set custom date reminders.] | [Events get buried under school deadlines and daily tasks, doesn't track subscription costs, account logins used, or total upcoming wallet drain.] | [Built strictly for trials and subscriptions, separating urgent money drains from everyday tasks with dedicated account tags and cost totals.] |
| [App Store Subscriptions] | [Automatically lists active mobile subscriptions tied to that single store account.] | [Only shows one account at a time, misses web-based trials, and takes multiple hidden menu taps to reach.] | [Tracks all trials—web or mobile, across all email accounts—on a single screen.] |
| [Subby] | [Dedicated subscription trackers with renewal alerts (and automatic bank detection on Rocket Money).] | [Free tiers either cap how many subscriptions you can track, show ads, or demand linking bank accounts that don't support local usage well.] | [100% free and ad-free with no bank or e-wallet linking required, focused on multi-account email tagging and plain-language simplicity and intuitivity.] |

### 3.5 Technology choice

> Choose the simplest technology that delivers the value proposition. "No emerging technology needed" is an acceptable, defensible answer.

**Options considered:**

Option A: Responsive Web App / PWA (HTML/CSS/JS or React + Supabase free tier / LocalStorage)

Option B: Native Android App (Kotlin / Flutter)

Option C: Automated Email-Scanning App (Web + Gmail API / AI parser)

**Weighted decision matrix** (scores 1–5, higher is better):

| Option | Solves the problem ×3 | Team skills ×2 | Cost ×2 | Privacy ×2 | Time to MVP ×1 | Total /50 |
|---|---|---|---|---|---|---|
| [Option A] | 4 (12) | 5 (10) | 5 (10) | 5 (10) | 5 (5) | 47 / 50 |
| [Option B] | 5 (15) | 3 (6) | 4 (8) | 5 (10) | 3 (3) | 42 / 50 |
| [Option C] | 4 (12) | 2 (4) | 2 (4) | 1 (2) | 2 (2) | 24 / 50 |

**Chosen technology and rationale:** [Which option you chose, and which pain or requirement it addresses.]

Option A: Responsive Web App / PWA . A responsive web app works seamlessly on both laptops and Android phones without requiring an app store download. It uses familiar web technologies, costs nothing to host on free tiers (Vercel/GitHub Pages + Supabase), and completely avoids the RA 10173 privacy risks of scanning users' private Gmail inboxes or linking live e-wallets. Most importantly, its simple CRUD + countdown architecture guarantees a working MVP within a single semester.

## 4. Preliminary Requirements

### 4.1 Functional requirements (user stories)

> Format: As a **[user]**, I want **[action]** so that **[benefit]**.

| ID | User story | Priority (MoSCoW) |
|---|---|---|
| FR-01 | As a [multi-account user], I want [to log a free trial or subscription with its app name, email/account tag, price, and end date] so that [I never forget which login holds an active trial]. | Must |
| FR-02 | As a [budget-conscious user], I want [to view my active trials on a color-coded countdown dashboard with early expiry alerts and mark them as canceled] so that [I can stop services before they auto-charge my wallet]. | Must |
| FR-03 | As a [busy student], I want [to pick from quick-add presets for common apps (like Canva, Netflix, and Spotify)] so that [I can log a new trial in under 10 seconds without typing everything from scratch]. | Should |
| FR-04 | As a [user trying to protect my budget], I want [to see a summary of my total upcoming charges and total pesos saved from canceled trials] so that [I can track how much money I kept safe]. | Could |
| FR-05 | As a [user], I want [the app to automatically scan my Gmail inboxes and GCash/Maya accounts to detect and cancel trials on its own] so that [I don't have to enter anything manually]. | Won't (this time) |

### 4.2 Non-functional requirements

> Make each one measurable: "fast" is not a requirement; "updates within 5 seconds" is.

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Performance | [The countdown dashboard must load and reflect newly added or updated trials within 2 seconds on a standard 4G mobile data connection.] |
| NFR-02 | Usability | [A user must be able to log a new trial in under 15 seconds using no more than 4 required input fields, with all dashboard warning text displayed at a minimum 16px font size and WCAG AA high contrast for less media-literate users.] |
| NFR-03 | Security / privacy | [In compliance with RA 10173, the app must collect 0 bank passwords, card numbers, or e-wallet MPINs, serve all traffic over HTTPS, and hash user authentication passwords (via bcrypt/Supabase Auth).] |
| NFR-04 | Compatibility | [The responsive web interface must render cleanly without horizontal scrolling on screen widths from 360px (Android mobile) to 1920px (desktop) across the latest versions of Chrome, Safari, and Edge.] |

### 4.3 MoSCoW summary

> Test for a Must: if the app still solves your POV statement without this feature, it is not a Must. Keep the Must list short.

- **Must have:** [Manual trial CRUD (app name, email/account tag, price, end date), color-coded urgency countdown dashboard (days remaining), pre-expiry warning alerts, and trial status toggling (Active / Canceled).]
- **Should have:** [One-tap quick-add presets for common subscription apps (Canva, Netflix, Spotify, etc.) and a field for cancellation notes/links.]
- **Could have:** ["Total Money Saved" calculator and total upcoming monthly charge summary.]
- **Won't have (this time):** [Automated Gmail inbox scanning, live GCash/Maya/bank account integration, and automated subscription cancellation on external platforms.]

---

## 5. Minimum Viable Product (MVP)

> The smallest version of the app that still solves the core problem for your primary persona. It is the scope you commit to finishing this semester.

### 5.1 MVP features

[List the features in the MVP; they should match your Must list.]

1. [Manual Trial & Subscription Logger (CRUD): A fast 4-field form letting users add, edit, and delete active trials (app name, email/account used, renewal price, and trial end date).]
2. [Color-Coded Countdown Dashboard: A high-contrast list of active trials sorted by urgency (days remaining until charge) with plain-language badges and a one-click "Mark as Canceled" button.]
3. [Pre-Expiry Warning Alerts: Proactive reminders triggered before a trial converts into a paid plan (e.g., 3 days and 1 day before the end date), clearly stating which email account to open and how much is about to be deducted.]

### 5.2 Out of scope

- [Feature or capability not included, and why]
- [Automated Gmail / inbox scanning: Excluded due to RA 10173 privacy risks, strict Google OAuth verification hurdles, and high development complexity for a solo one-semester project.]
- [Live GCash, Maya, or bank account linking: Excluded because financial APIs are restricted or costly, and keeping financial logins out of the app is core to user privacy and trust.]
- [Automated one-click external cancellation: Excluded because third-party platforms (like Canva or Google Play) do not expose open APIs allowing external apps to cancel subscriptions on a user's behalf.]
- [Native mobile app store release (Google Play / App Store): Excluded because a responsive web app/PWA already runs cleanly on both Android phones and laptops without developer registration fees.]

### 5.3 Constraints and assumptions

- **Constraints:** [Constraints: Solo student developer; strict one-semester deadline (CCC181); zero budget (must run completely on free hosting and database tiers such as Vercel/GitHub Pages and Supabase or LocalStorage).]
- **Assumptions:** [Users have a smartphone or laptop with a modern browser and periodic internet access; users are willing to spend 10–15 seconds logging a free trial right after signing up (or have a tech-savvy family member log it for less media-literate household members).]

### 5.4 Feasibility check (TELOS)

| Dimension | Key question | Your assessment |
|---|---|---|
| Technical | Can I build it with my skills and tools? | [Yes. The MVP is a straightforward CRUD web app with date-countdown logic and basic notification triggers.] |
| Economic | Do the benefits justify the costs? | [Yes. Hosting and development cost ₱0 using free-tier tools, which can potentially stop a positive number of money.] |
| Legal | Does it comply with law and policy (e.g., RA 10173)? | [Yes. Collecting zero bank credentials, card numbers, or e-wallet MPINS aligns cleanly with RA 10173 data minimization.] |
| Operational | Will people use it, and can it be run? | [Yes. A 4-field entry form takes seconds to use, plain high-contrast warnings help less media-literate users immediately understand upcoming charges, and a serverless/free-tier setup needs minimal upkeep.] |
| Schedule | Can I deliver the MVP this semester? | [Yes. By cutting bank/email automation and sticking strictly to the manual logger, countdown dashboard, and expiry alerts, the MVP fits comfortably inside one semester.] |

**Verdict:** [Feasible if I can actually do it]

---

## Submission Checklist

- [X] File saved as `activities/proposed-application/README.md` in my CCC181 repository
- [X] All `[bracketed placeholders]` replaced and guidance blockquotes removed
- [X] Sections 1–5 complete
- [X] Images (if any) placed in `images/` and displaying correctly on GitHub
