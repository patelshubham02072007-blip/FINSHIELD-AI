# FINSHIELD AI — Extended Local Prototype v2

## Run
Windows 10/11 + Python 3.10 or newer:
1. Extract this ZIP.
2. Double-click `run_windows.bat`.
3. Open http://127.0.0.1:5000.

The launcher creates a virtual environment, installs Flask and starts the local app. Keep the terminal open while using the website.

## Included working modules
- Command Center with local demo case metrics
- Transparent rule-based message / URL / payment content scanner
- Scam DNA graph from fictional demo indicators
- Payment Trust Firewall checklist (advisory only)
- Counterfactual score simulator (illustrative, not calibrated)
- Evidence Vault with local SQLite records and SHA-256 hashes
- Identity Review checklist (records user-performed checks; does not authenticate identities)
- Scam Journey Guide with educational stages and safety actions
- Victim Rescue incident record and local hash
- Official Help & Sources directory (manual links, no live feed)
- Research Lab with clearly labelled synthetic scenarios
- JSON API health endpoint at `/api/health`

## Important truth-in-labeling
This is a functional local web prototype, not a production financial security service. The scanner is rule-based; no trained model is included. The five sample cases are fictional. SEBI/RBI/CERT-In/cybercrime links are manual resources, not connected APIs. No live threat feed, deepfake classifier, bank integration, payment interception, automatic regulatory verification, or fund recovery is implemented. Risk scores are not probabilities and a low score does not mean safe.

## Data and privacy
Records are stored in `data/finshield.db` on this computer. Do not enter OTPs, UPI PINs, passwords, full card numbers, or confidential account credentials. Incident records can contain personal information; keep this folder private and delete the local database if no longer needed. The prototype has no user login or encryption and should not be exposed to the public internet.

## India reporting guidance
For suspected financial cyber fraud, contact your bank through independently verified official channels and report promptly through the National Cyber Crime Reporting Portal (https://cybercrime.gov.in/) or helpline 1930. The app does not submit reports.

## Research next steps
Collect permitted, documented datasets; record source and collection timestamps; define ground-truth labels; build campaign/time-based splits; train and evaluate models; perform security and privacy review; and validate with users and financial-sector partners before production use.

## Deploy to GitHub + Vercel

This project is configured for Vercel's native Flask detection. In GitHub, upload the *contents* of this project folder (so `app.py`, `requirements.txt`, `vercel.json`, and `public/` are at the repository root), not an extra nested folder. In Vercel, import that repository and set Framework Preset to Other / let Vercel detect Flask, Root Directory to `.` (if the files are at repository root), and leave Build Command and Output Directory empty/default. Deploy.

If you upload the ZIP with its outer `FINSHIELD_AI_Prototype` folder intact, set Vercel Root Directory to `FINSHIELD_AI_Prototype` instead.

## Vercel deployment limitation
Vercel Functions are stateless/ephemeral. On Vercel, this prototype uses `/tmp/finshield_vercel.db` so the site can start and demo data can be loaded, but saved Evidence Vault and Victim Rescue entries are temporary and may disappear between function instances or deployments. This is NOT permanent storage. For durable multi-user records, connect a managed database such as Vercel Postgres/Neon/Supabase and add authentication, access controls, encryption, retention rules and privacy review before accepting real incident data. Do not enter real personal or financial information into this demo deployment.

## Correct Vercel root layout
This ZIP is intentionally packaged with `app.py`, `requirements.txt`, `vercel.json`, `templates/`, `data/`, and `public/` directly at the ZIP root. Extract it, then upload the CONTENTS of this folder to the top level of the GitHub repository. Do not upload an extra parent folder.

Vercel serves `/static/style.css` and `/static/app.js` from `public/static/` using its CDN. Flask serves the dynamic routes. No custom rewrite is needed; Vercel detects the top-level Flask `app` in `app.py`.

For Vercel deployment use Python 3.13, leave Build Command and Output Directory at their defaults, and do not set a custom Output Directory.
