# MAX T10 — registration form plan (ready to build, free)

## Problem, verified 2026-11-24 evening
The MAX T10 site built today (`~/workspace/ts-spaces/max-t10-cricket-league/index.html`)
has a registration form, but Submit does NOT save anything on the site.
It opens the visitor's own email app with a mailto to delta1here@gmail.com
and asks them to press send. Checked in the file: lines ~868-901,
`window.location.href = "mailto:delta1here@gmail.com?subject=" + ...`.

That works only if the visitor has an email app set up and actually presses
send. On many phones it fails or people abandon it — and every registration
that does arrive is a separate email, not one list. For a league meant to be
used across India at large scale, entries will leak and there is no count of
how many registered. The reference site supert10league.com (checked
2026-11-24) even shows a "Number of Players Registered" counter — MAX T10
has no way to count yet.

## Fix — free Google Form + Sheet (keeps the site static and secure)
No server, no database on the site, no cost — same security as now.
Every entry lands automatically in one Google Sheet, works on any phone
browser, and Charan can see the total count at a glance.

## Exact form to create (same fields as the site form)
Form title: **MAX T10 Cricket League — Player Registration (Season 1)**
Description line: "Registrations open January 2027. Fill this form to join
the early list — selected players enter the pool for the April 2027 auction.
Fee: to be announced." (Change the fee line only when Charan confirms it.)

Questions, in this order:
1. Full name — Short answer, Required
2. Age — Short answer, Required (numbers only)
3. Phone (WhatsApp) — Short answer, Required (10-digit mobile)
4. City — Short answer, Required
5. State — Dropdown, Required: Andhra Pradesh, Telangana, Kerala,
   Karnataka, Tamil Nadu, Maharashtra, Goa, Puducherry
6. Playing role — Dropdown, Required: Batsman, Bowler, All-Rounder,
   Wicket-Keeper
7. Current team / club — Short answer, Not required

Settings: Link to Sheets (Responses tab → green Sheets icon → Create a new
spreadsheet). Turn ON "Collect email addresses" only if he wants it — the
site form does not ask for email, so leave it OFF to match. Leave "Limit to
1 response" OFF (shared phones at grounds would get blocked).

## Steps for Charan (10 min, his Google account — Muse cannot do this part)
1. forms.google.com open chey → Blank form.
2. Title + description paina unna line type chey.
3. 7 questions paina list prakaram add chey (Required marks marchipoku).
4. Responses tab → Sheets icon → Create a new spreadsheet.
5. Send button → Link copy chesi naku pampu.

## After he sends the form link
Ask the site builder (do NOT hand-edit `~/workspace/ts-spaces/`) to replace
the mailto form on the Register page with a button/link to the Google Form
("Register on Google Form"), keeping the same fields note. Keep the
delta1here@gmail.com contact as it is. Test: submit one test entry from his
phone, check it appears as one row in the Sheet.

## Still needed from Charan (already asked today, do not re-ask as new)
Registration fee (or free?), exact January/April/May dates, 8 official team
names, his phone number, official logo file. The Google Form does NOT wait
for any of these — build it now, add the fee line later.
