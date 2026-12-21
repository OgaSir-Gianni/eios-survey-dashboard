# EIOS anomaly detection survey dashboard

A one-page site that shows the results of the KoboToolbox survey in plain language, for GitHub Pages.
It reads `data/submissions.json`, which a scheduled GitHub Action refreshes from Kobo every six hours.

## Files

| File | What it is |
|---|---|
| `index.html` | The dashboard. Nothing to configure. |
| `data/submissions.json` | The responses. Ships with **sample data** so you can see the page; the Action replaces it with real data. |
| `scripts/fetch_kobo.py` | Pulls responses from Kobo and removes personal data (the follow-up email) before saving. |
| `.github/workflows/update-data.yml` | Runs the script every 6 hours and when you press "Run workflow". |

## Set-up (about 15 minutes)

1. **Create a repository on GitHub** (for example `eios-survey-dashboard`) and upload all of these files, keeping the folder structure. The `.github` folder is hidden on some computers; if you drag-and-drop, make sure it is included.

2. **Turn on GitHub Pages.** Repository → Settings → Pages → under "Build and deployment" choose *Deploy from a branch*, branch `main`, folder `/ (root)` → Save. After a minute the site address appears at the top of that page. Open it: you should see the dashboard with the yellow "Sample data" banner.

3. **Give the Action access to Kobo.** Repository → Settings → Secrets and variables → Actions.
   - *Secrets* tab → New repository secret:
     - `KOBO_TOKEN` — in Kobo, click your avatar (top right) → Account settings → Security → copy the API key.
     - `KOBO_ASSET_UID` — open the survey project in Kobo and copy the id from the address bar: the part after `/forms/`, which starts with `a` (for example `aK7xQ2…`).
   - *Variables* tab → New repository variable:
     - `KOBO_URL` — the address of your Kobo site, everything before `/#/`, for example `https://kf.kobotoolbox.org` or your organisation's own Kobo address.

4. **Run it once by hand.** Repository → Actions → "Update survey data" → Run workflow. When it finishes (green tick), `data/submissions.json` is replaced with the real responses and the sample banner disappears from the site. If it fails with a red cross, open the run and read the message: it is almost always a wrong URL, token or project id.

5. **Done.** From now on the data refreshes automatically every six hours. You can also press "Run workflow" any time you want fresh numbers (for example right before a meeting).

## Good to know

- **Who can see the data.** On a free GitHub plan, Pages sites and their files are public, so anyone with the link can open the dashboard and download `data/submissions.json`. The file contains no names or email addresses, but it does contain each person's individual answers, including free-text comments, country and institution. If that is a concern, use a private repository with GitHub Pages (needs GitHub Pro, Team or Enterprise), or share the link only within the team.
- **Changing the refresh time.** Edit the `cron` line in `.github/workflows/update-data.yml`. `0 */6 * * *` is every 6 hours; `0 7 * * *` would be once a day at 07:00 UTC.
- **After the survey closes.** You can delete the schedule lines from the workflow, or just leave it; the data will simply stop changing.
- **If the Kobo form changes.** The dashboard knows the questions and answer codes of the deployed form. If a question or answer option is added or renamed in Kobo, the page needs a matching update.
