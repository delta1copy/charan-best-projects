# MAX T10 — Registration System (Demo Prototype)

Registration system for the **MAX T10 Cricket League** — a real tennis-ball
cricket league.

- **League dates:** 30 May – 6 June 2027, Hyderabad
- **Coverage:** 8 South Indian states — Andhra Pradesh, Telangana, Kerala,
  Karnataka, Tamil Nadu, Maharashtra, Goa, Puducherry
- **Format:** 10 overs a side; a big six is worth 10 runs; every 10th ball
  counts double; the 10th over is the MAX over
- **Timeline:** registrations from January 2027, auction in April 2027,
  league in May–June 2027
- **League links:** Instagram [@maxt10cricketleague](https://instagram.com/maxt10cricketleague) · info@maxt10.com

## What this is

A **working DEMO prototype** of the registration flow. It shows exactly how
a player will register on the league website:

1. **Registration form** — name, age, phone (WhatsApp), city, state,
   playing role, current team/club
2. **Fee screen** — shows a SAMPLE fee
3. **Payment screen** — shows a SAMPLE UPI QR (marked "DO NOT PAY")
4. **Payment proof** — upload a payment screenshot or enter the UTR number
5. **Confirmation** — "Registration Received" screen
6. **Admin table** — sample entries showing how the league admin panel
   will look

## ⚠️ Demo — no real money

This prototype is clearly labelled **DEMO** on every screen:

- The fee is a **sample fee** — the real registration fee has **not** been
  confirmed by the league yet, so no amount is shown here. Anyone asking
  you to pay from this demo page is not the league.
- The QR code is a **sample graphic, not a real QR code** — do not pay.
- No real registrations are stored — entries stay in the browser only.

## Files

| File | What it is |
|---|---|
| `index.html` | The registration prototype (4 screens: form → fee → QR → confirmation + admin table). Open this file. |
| `league-overview.html` | League info page — format, states, timeline, venues. |
| `docs/registration-plan.md` | The plan behind the form: why it exists, the exact form fields, and the Google Form fallback. |

## Run it

Open `index.html` in any browser — no server, no build step, no
dependencies. It is a single self-contained HTML file.

## Planned production stack

The live system (to be built after the league approves this prototype)
is planned as:

- **Hosting:** Vercel (with CDN)
- **Backend + database:** Supabase (Postgres) with row-level security —
  players can only submit; only a password-protected admin can view
  registrations
- **Payments:** the league's own UPI QR; the league verifies payments
  itself — no payment data is stored, only a payment screenshot and UTR
  number
- **Security:** HTTPS, CAPTCHA, rate limiting, daily backups
- **Fallback:** a direct Google Form link if the on-site form is ever down

## Status

- Prototype: done, awaiting league review
- Registration fee: **to be confirmed** by the league
- Team names, venue list, official logo: **to be confirmed**

Designed by Charan
