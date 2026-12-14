# Runbook: Stillgale Works website

Follow the steps exactly and in order. Every change ends with the quality gates. If a gate fails, fix it and run the gates again. Never publish with a failed gate.

- Live site: https://stillgale-works.github.io
- Repository: `stillgale-works/stillgale-works.github.io` (public, branch `main`, GitHub Pages serves the `/docs` folder)
- Copy on the PC: `Documents\Stillgale Works\ContentCreator\assets\stillgale\website\`
- Design rules: `WEB_BRAND.md`. Read it before changing any text or style.

## 1. What is where
| Path | What it is |
|---|---|
| `site.json` | Name, base URL, contact email, description, year, date of the legal pages |
| `apps.json` | One entry per app. Builds `/apps/` and `/apps/<slug>/privacy/` |
| `src/pages/*.html` | Home, privacy, terms, 404. The first line is a JSON comment with path and title |
| `src/templates/base.html` | Header, footer and meta tags shared by every page |
| `src/assets/` | CSS, the hero script, fonts, images |
| `src/root/` | Files copied to the site root (favicon, web manifest) |
| `build.py` | Builds `docs/` and runs gates G1 to G3 |
| `docs/` | Built site. Never edit by hand, always rebuild |
| `tools/og.html`, `tools/og.js` | Source of the social preview image |

## 2. Menu

### A. Add a privacy page for a new app
1. Collect the facts from the app's own thread or spec. Do not guess. You need: the public name, kind, platforms, every piece of data the app or its SDKs collect and why, every third-party SDK (ads, analytics, crash reports, purchases) with its privacy policy link, the device permissions, and whether the app is aimed at children.
2. If any fact is missing, stop and get it. A privacy policy with a wrong fact is worse than none.
3. Add an entry to `apps.json` (schema in section 3). Use `"status": "draft"` while the facts are still open, because drafts are not built.
4. Run the gates (section 4).
5. Publish (section 5).
6. Give the Play thread the URL `https://stillgale-works.github.io/apps/<slug>/privacy/`. It goes into Play Console under App content > Privacy policy, and into the app itself.
7. The answers in Play Console's Data safety form must match this page line by line. Check both whenever either one changes.

### B. Change an app's privacy page
Edit its entry in `apps.json`, set `effective` to the date the change takes effect, then gates and publish. A slug never changes after release, because the store listing links to it.

### C. Change text on the home page or the legal pages
1. Edit the file in `src/pages/`. Keep the voice rules in `WEB_BRAND.md`.
2. If you changed privacy or terms, update `legal_effective` in `site.json`.
3. Gates, then publish.
4. Privacy and terms are also the URLs registered for the Google OAuth app "Stillgale Works". Keep section 5 of the privacy page (Google API services) accurate whenever the scopes we use change.

### D. Launch of the full site (later)
Remove the pill from `base.html`, the notice in the hero, the word "Preview" in the hero label and the "04 / Next" section. Add product pages as new files in `src/pages/`. This is a new first-time setup, so it is done at top quality before this runbook is extended.

### E. Regenerate the social preview image
Only needed if the hero or headline changes.
```
python build.py
copy tools\og.html docs\og.html
python -m http.server 8765 --directory docs      (leave it running)
node tools/og.js                                  (second terminal, needs Playwright)
python build.py --check                           (removes og.html from docs again)
```

### F. Contact form
- The form on the home page (`src/assets/js/contact.js`) posts JSON to a Google Apps Script web app owned by the Stillgale Works Google account (project name "Stillgale Works contact form"). The script mails each message to the studio inbox and stores nothing.
- Source: `tools/contact-form/Code.gs` (+ `appsscript.json`, scope: send email only). URL: `site.json` > `contact_endpoint`.
- To change the script: edit it in the Apps Script editor, then Deploy > Manage deployments > edit > New version, so the URL stays the same. Keep `tools/contact-form/` in step with the editor.
- Test after every change: send one real message from the live form and check that it arrives in the inbox. (From a terminal: POST without `-X POST`, so the redirect is followed as a GET, as browsers do.)
- Limits: about 20 messages per hour in total; a hidden field and a 3-second timing check stop most spam (both answer "ok" silently).
- Opening the `/exec` URL in a browser that is signed in to several Google accounts can show "file cannot be opened". That is a Google sign-in quirk, not a fault: the site calls it anonymously.

## 3. `apps.json` entry
```json
{
  "slug": "app-name",
  "name": "App Name",
  "kind": "Game",
  "platforms": ["Android"],
  "status": "testing",
  "summary": "One plain sentence that says what the app is.",
  "effective": "1 February 2027",
  "store_url": "",
  "collects": [
    {"data": "Advertising ID", "purpose": "Showing and measuring ads", "processor": "Google AdMob", "retention": "Set by the provider"}
  ],
  "third_parties": [
    {"name": "Google AdMob", "purpose": "Shows ads in the free version.", "policy": "https://policies.google.com/privacy"}
  ],
  "ads": "One or two sentences on ads, or leave the key out.",
  "purchases": "One or two sentences on purchases, or leave the key out.",
  "permissions": [
    {"name": "Notifications", "why": "To remind you of a daily goal, only if you turn it on."}
  ],
  "children": "Leave out for the default (not directed at children under 13). For a family app, describe the protections here.",
  "deletion": "Leave out for the default (uninstall removes local data, email for the rest)."
}
```
- Required: `slug`, `name`, `kind`, `status`, `summary`, `effective`.
- `status` is one of `draft` (not built), `coming`, `testing`, `released`.
- With an empty `collects` list the page states that the app collects no personal data. Only do that when it is true for the app and every SDK inside it.
- An app aimed at children needs its own `children` text and must follow the Google Play Families policy. Bring that case to a top-quality thread first.

## 4. Quality gates
| Gate | Check | How |
|---|---|---|
| G1 | No broken links, anchors or placeholders | `python build.py --check` |
| G2 | No other brand names, no personal name, no production or tooling claims, no leftover metadata | `python build.py --check`, and read every changed sentence yourself |
| G3 | No third-party requests. The only allowed outside request is the contact form's POST to `contact_endpoint` | `python build.py --check` |
| G4 | Looks right at 1440 px and 390 px wide: no overflow, no clipped text, hero animates, header pill fits | Open `docs/` with `python -m http.server 8765 --directory docs` and screenshot the changed pages at both widths |
| G5 | Facts are true: each app page matches the app and its Data safety form, and dates are right | Compare with the source facts |
| G6 | Live check after publishing | Open the changed URLs on the live site. They must return 200 and show the new version |

Checklist before every publish:
- [ ] `python build.py --check` prints "checks: all passed"
- [ ] Screenshots at 1440 px and 390 px were looked at
- [ ] No brand other than Stillgale Works is named, and no personal name or address
- [ ] `git status` shows only the files you meant to change

New images must have their metadata removed before they go into `src/assets/img/` (re-save PNGs, delete `<metadata>` from SVGs). G2 fails otherwise.

## 5. Publish
Double-click `ContentCreator\tools\profile_sync\push_stillgale_site.cmd`. It runs `python build.py --check`, commits, and then publishes the commit. Or do it by hand from the repository folder:
```
python build.py --check
git add -A
git commit -m "Describe the change in one line"
```
After committing, publish with `push_git_tree.py` (see the .cmd): `git push` does not work on this PC.
Publishing account: the gh login `stillgaleworks-arch` (owner of the Stillgale-Works org) publishes this site. No personal account is used for it; the .cmd switches gh back to the PC's everyday login afterwards.
GitHub Pages serves `main` /docs and updates within about two minutes. Then run G6.

A change to existing published content (a fix, a date, an app page whose facts are confirmed) can be published without asking. Anything that says something new about the business in public needs the owner's yes first.

## 6. URLs to hand out
| Use | URL |
|---|---|
| Google Play developer website | https://stillgale-works.github.io/ |
| Google OAuth app: home page | https://stillgale-works.github.io/ |
| Google OAuth app: privacy policy | https://stillgale-works.github.io/privacy/ |
| Google OAuth app: terms of service | https://stillgale-works.github.io/terms/ |
| Google OAuth app: authorised domain | stillgale-works.github.io |
| App privacy policy (Play Console and in the app) | https://stillgale-works.github.io/apps/<slug>/privacy/ |
| Contact and support email | stillgaleworks@gmail.com |

## 7. First-time setup (done 14 Dec 2026, kept for reference)
1. Create the public repository `stillgale-works.github.io` in the organisation `stillgale-works` and push this folder to `main`.
2. Repository Settings > Pages > Source "Deploy from a branch", branch `main`, folder `/docs`.
3. Wait for the first deployment, then run G6 on every page.
