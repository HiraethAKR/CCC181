# Week 3 Accessibility Check — Expect The Unexpected

## 9a. Lighthouse Accessibility Scores (Mobile)

| Screen | URL | Final Score | Screenshot |
| --- | --- | --- | --- |
| **Log Trial** | `/add` | 100 / 100 | ![Lighthouse Log Trial](screenshots/lighthouse-add.png) |
| **Trial Watch** | `/trial/1` | 100 / 100 | ![Lighthouse Trial Watch](screenshots/lighthouse-trial.png) |
| **Watchdog Dashboard** | `/dashboard` | 100 / 100 | ![Lighthouse Watchdog Dashboard](screenshots/lighthouse-dashboard.png) |

### Issues Found and Fixed
1. **Small touch targets on mobile (`.btn-sm`):** The quick-preset buttons on `/add` and the `Warn` / `Canceled` / `Charged` action buttons in `/dashboard` initially used a smaller height (`38px`), which fell short of the 44 × 44 px mobile touch-target guideline for Lina's persona. **Fix:** Updated `static/css/style.css` so `.btn` and `.btn-sm` enforce `min-height: 44px; min-width: 44px;`.
2. **Identical action button labels in table rows:** Multiple rows with buttons labeled simply `Warn`, `Canceled`, and `Charged` would sound identical to a screen reader. **Fix:** Added explicit `aria-label` attributes naming the trial number and app name on every row button (e.g., `aria-label="Mark trial 1 (Canva Pro) as canceled"`).

---

## 9b. Keyboard-Only Navigation Test

Tested all three workflows using only `Tab`, `Shift+Tab`, `Enter`, `Space`, and arrow keys:

1. **Skip link:** Pressing `Tab` once from the top of any page reveals the `"Skip to main content"` link (`visually-hidden-focusable`), and pressing `Enter` moves focus directly to `<main id="main">`.
2. **Logging a trial from home:** Used `Tab` to reach `"Log a Free Trial"`, pressed `Enter`, tabbed through the quick presets and all 5 inputs (`app_name`, `account_email`, `service_id`, `price`, `end_date`), and submitted with `Enter`. Focus outlines remained visible on every input and button.
3. **Filtering and acting on the Watchdog Dashboard:** Tabbed to the `#service_id` dropdown, used Up/Down arrow keys to choose a category, tabbed to `Filter` and pressed `Enter`. Tabbed to `Warn next urgent` and row action buttons (`Warn`, `Canceled`, `Charged`) and triggered them via `Enter`.

---

## 9c. Manual Accessibility Checklist

| Check | Log Trial (`/add`) | Trial Watch (`/trial/<id>`) | Watchdog (`/dashboard`) |
| --- | --- | --- | --- |
| Every input has a visible label | ✅ (`<label for="...">` on all 5 fields) | ✅ (No text inputs; clear text labels) | ✅ (`<label for="service_id">` on filter) |
| Error messages say what to do, in text | ✅ (Specific text under each invalid field + `aria-describedby`) | ✅ (N/A) | ✅ (N/A) |
| Status is shown in words, not only color | ✅ (Text alert banner) | ✅ (`Active`, `Warned — Cancel Soon`, `Canceled`, `Charged`) | ✅ (`Active`, `Warned` badge words + days left text) |
| Text and buttons are readable at 375 px with no sideways page scroll | ✅ (Single stacked column) | ✅ (Centered responsive card) | ✅ (Table scrolls inside `.table-responsive` box) |
| Buttons are at least about 44 × 44 px on a phone | ✅ (Enforced via `min-height: 44px` in `style.css`) | ✅ (Full-width 44px+ buttons) | ✅ (Enforced 44 × 44 px min size on `.btn-sm`) |
| Page has one `<h1>` and headings in order | ✅ (Single `<h1 class="h3">`) | ✅ (Single `<h1 class="h3">`) | ✅ (Single `<h1 class="h3">`) |
| `<html lang="en">` is set | ✅ (Set in `templates/base.html`) | ✅ (Set in `templates/base.html`) | ✅ (Set in `templates/base.html`) |