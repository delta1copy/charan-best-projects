# Tirumala Pilgrim Guide

A free pilgrim guide website for Tirumala — built for real pilgrims, with
verified information only.

**Live site:** https://tirumala-guide.netlify.app

## What it is

A single-page guide that helps a first-time pilgrim plan a Tirumala trip:
where to stay, how to reach the hill, which temples to visit, laddu prasadam,
the Varaha Swamy darshan order, and answers to common questions.

## Features

- **8 screens** — Home, Rooms, Tirumala Hill, Tirupati Town, Laddu, Varaha
  Swamy, Questions, Sources
- **English + Telugu** — full language toggle on every screen
- **Verified TTD facts** — every fact is sourced from official TTD pages
  (ttdevasthanams.ap.gov.in, news.tirumala.org) with a source label and a
  last-checked date on screen; nothing is copied from blogs or social media
- **Videos** — the Varaha Swamy explainer plays in both Telugu and English
- **Suggestion form** — visitors can send corrections/suggestions via
  Netlify Forms (delivered by email); suggestions are reviewed and applied
  on the 1st of every month
- **No bookings, no payments** — information only

## Tech

- Static HTML, CSS and JavaScript — no backend, no database, no build step
- Hosted on Netlify (free tier)
- Forms: Netlify Forms

## Files

| File | What it is |
|---|---|
| `index.html` | The whole site — one self-contained file |
| `sitemap.xml` | Sitemap for search engines |

## A note on the file size

`index.html` is **42.85 MB (42,850,104 bytes)**. That is large for a single
HTML file, but it is deliberate: the videos and images are inlined as base64
inside the file so the site works as one self-contained page with no
separate asset hosting. GitHub allows single files up to 100 MB, so this
file is fine here. The original source video files are not included in this
repo — they are already inlined in `index.html`.

## Run it

Open `index.html` in any browser, or serve it locally:

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

## Sources

All facts on the site come from official TTD pages. The site's Sources
screen lists them. Dates and programmes change — the live site is checked
against the official portal and updated when TTD announces changes.

Designed by Charan
