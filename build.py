#!/usr/bin/env python3
"""Build the Stillgale Works website.

    python build.py            build src/ + apps.json into docs/
    python build.py --check    build, then run the quality gates

Only the Python standard library is needed. GitHub Pages serves docs/.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "docs"

# Words that must never appear on the public site (see RUNBOOK.md, gate G2).
FORBIDDEN = [
    "yawnling", "copebuster", "small hours", "smallhours", "luna reads",
    "little lantern", "artificial intelligence", "chatgpt", "claude",
    "anthropic", "openai", "c2pa", "lorem ipsum", "todo",
]
FORBIDDEN_WORDS = [r"\bAI\b", r"\bLLM\b", r"\bGPT\b"]

APP_STATUS = {
    "released": "Released",
    "testing": "In testing",
    "coming": "Coming soon",
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def fill(text: str, values: dict) -> str:
    """Replace {{key}} placeholders. Unknown keys raise, so typos fail the build."""
    def sub(match: re.Match) -> str:
        key = match.group(1)
        if key not in values:
            raise KeyError(f"unknown placeholder {{{{{key}}}}}")
        return str(values[key])
    return re.sub(r"\{\{(\w+)\}\}", sub, text)


def load_page(path: Path) -> tuple[dict, str]:
    raw = path.read_text(encoding="utf-8")
    match = re.match(r"\s*<!--(\{.*?\})-->\n", raw, flags=re.S)
    if not match:
        raise ValueError(f"{path.name}: missing front matter comment")
    return json.loads(match.group(1)), raw[match.end():]


def out_path(url_path: str) -> Path:
    if url_path.endswith("/"):
        return OUT / url_path.strip("/") / "index.html"
    return OUT / url_path.lstrip("/")


def render(meta: dict, body: str, site: dict, base: str) -> str:
    values = dict(site)
    values.setdefault("body_class", "")
    values.update({"description": site["description"], "scripts": ""})
    values.update(meta)
    values["scripts"] = fill(values["scripts"], values)
    values["content"] = fill(body, values)
    values["title"] = esc(values["title"])
    values["description"] = esc(values["description"])
    page = fill(base, values)
    if meta.get("noindex"):
        page = page.replace(
            '<meta name="theme-color"',
            '<meta name="robots" content="noindex">\n<meta name="theme-color"', 1)
    return page


# ---------------------------------------------------------------- apps

def load_apps() -> list[dict]:
    apps = json.loads((ROOT / "apps.json").read_text(encoding="utf-8"))
    seen = set()
    for app in apps:
        for key in ("slug", "name", "kind", "status", "summary", "effective"):
            if not app.get(key):
                raise ValueError(f"apps.json: app is missing '{key}': {app}")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", app["slug"]):
            raise ValueError(f"apps.json: bad slug '{app['slug']}'")
        if app["slug"] in seen:
            raise ValueError(f"apps.json: duplicate slug '{app['slug']}'")
        if app["status"] not in (*APP_STATUS, "draft"):
            raise ValueError(f"apps.json: bad status '{app['status']}'")
        seen.add(app["slug"])
    return [a for a in apps if a["status"] != "draft"]


def apps_index(apps: list[dict]) -> tuple[dict, str]:
    meta = {
        "path": "/apps/",
        "title": "Apps · Stillgale Works",
        "description": "Apps and games by Stillgale Works, with the privacy policy for each one.",
        "body_class": "doc",
    }
    if apps:
        rows = "\n".join(
            f'    <li><span class="st">{esc(APP_STATUS[a["status"]])}</span>'
            f'<span class="what">{esc(a["name"])}</span>'
            f'<span class="note"><a href="/apps/{a["slug"]}/privacy/">Privacy policy</a></span></li>'
            for a in apps)
        listing = f'  <ol class="log mono">\n{rows}\n  </ol>'
        intro = "Every app we publish is listed here together with its own privacy policy."
    else:
        listing = ('  <ol class="log mono">\n'
                   '    <li class="now"><span class="st">In progress</span>'
                   '<span class="what">First release</span>'
                   '<span class="note">Not yet public</span></li>\n  </ol>')
        intro = ("Our first apps are in production and none has been released yet. "
                 "When one is, it appears here together with its own privacy policy.")
    body = f"""<article class="wrap prose">
  <p class="mono idx">Apps / Index</p>
  <h1>Apps</h1>
  <p class="big">{intro}</p>
{listing}
  <h2>Privacy, per app</h2>
  <p>Each app has a dedicated policy that states exactly what it collects, why, and who processes it. The rules that apply to everything we make are in our general <a href="/privacy/">Privacy Policy</a>.</p>
  <h2>Support</h2>
  <p>For help with any of our apps, write to <a href="mailto:{{{{email}}}}">{{{{email}}}}</a> and name the app and your device.</p>
</article>
"""
    return meta, body


def app_privacy(app: dict) -> tuple[dict, str]:
    name = esc(app["name"])
    meta = {
        "path": f"/apps/{app['slug']}/privacy/",
        "title": f"{app['name']} · Privacy Policy · Stillgale Works",
        "description": f"Privacy policy for {app['name']}, published by Stillgale Works.",
        "body_class": "doc",
    }
    parts: list[str] = []
    num = 0

    def section(title: str, inner: str) -> None:
        nonlocal num
        num += 1
        parts.append(f"  <h2>{num}. {title}</h2>\n{inner}")

    section("Who is responsible",
            f"  <p>{name} is published by Stillgale Works. For anything in this policy, write to "
            '<a href="mailto:{{email}}">{{email}}</a>.</p>')

    collects = app.get("collects", [])
    if collects:
        rows = "\n".join(
            "    <tr>"
            f"<th scope=\"row\">{esc(c['data'])}</th>"
            f"<td>{esc(c['purpose'])}</td>"
            f"<td>{esc(c.get('processor', 'Stillgale Works'))}</td>"
            f"<td>{esc(c.get('retention', 'Until no longer needed'))}</td></tr>"
            for c in collects)
        section("What the app collects",
                '  <div class="table"><table>\n'
                "    <thead><tr><th>Data</th><th>Why</th><th>Processed by</th><th>Kept for</th></tr></thead>\n"
                f"    <tbody>\n{rows}\n    </tbody>\n  </table></div>\n"
                "  <p>The app collects nothing beyond what is listed here.</p>")
    else:
        section("What the app collects",
                f"  <p>{name} does not collect, store or share any personal data. It has no accounts "
                "and works without sending information about you to us or to anyone else.</p>")

    third = app.get("third_parties", [])
    if third:
        items = "\n".join(
            f"    <li><strong>{esc(t['name'])}:</strong> {esc(t['purpose'])} "
            f"<a href=\"{esc(t['policy'])}\" rel=\"noopener\">Privacy policy</a></li>"
            for t in third)
        section("Services the app uses",
                "  <p>The app relies on the following providers, each of which processes data under its own policy:</p>\n"
                f"  <ul>\n{items}\n  </ul>")

    for key, title in (("ads", "Advertising"), ("purchases", "Purchases")):
        if app.get(key):
            section(title, f"  <p>{esc(app[key])}</p>")

    perms = app.get("permissions", [])
    if perms:
        items = "\n".join(
            f"    <li><strong>{esc(p['name'])}:</strong> {esc(p['why'])}</li>" for p in perms)
        section("Device permissions", f"  <ul>\n{items}\n  </ul>")
    else:
        section("Device permissions",
                "  <p>The app does not ask for access to your camera, microphone, contacts, location, photos or files.</p>")

    section("Children", f"  <p>{esc(app.get('children', 'The app is not directed at children under 13 and does not knowingly collect data from them.'))}</p>")

    section("Deleting your data",
            f"  <p>{esc(app.get('deletion', 'Uninstalling the app removes all data it stored on your device. If you believe we hold any data about you, email us and we will delete it within 30 days.'))}</p>")

    section("Your rights",
            "  <p>You can ask us what personal data we hold about you and ask us to correct or delete it, as described in our general "
            '<a href="/privacy/">Privacy Policy</a>. To do so, email <a href="mailto:{{email}}">{{email}}</a>.</p>')

    section("Changes",
            "  <p>When this policy changes, we update this page and its effective date before the change takes effect in the app.</p>")

    platforms = ", ".join(app.get("platforms", []))
    facts = " · ".join(x for x in (app["kind"], platforms, APP_STATUS[app["status"]]) if x)
    store = (f'\n  <p><a class="btn" href="{esc(app["store_url"])}" rel="noopener">View in store</a></p>'
             if app.get("store_url") else "")
    body = f"""<article class="wrap prose">
  <p class="mono idx">Apps / {name} / Privacy</p>
  <h1>{name}</h1>
  <p class="meta mono">Privacy Policy · Effective {esc(app['effective'])}</p>
  <p class="big">{esc(app['summary'])}</p>
  <p class="mono facts">{esc(facts)}</p>{store}
""" + "\n".join(parts) + "\n</article>\n"
    return meta, body


# ---------------------------------------------------------------- build

def build() -> list[str]:
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "assets", OUT / "assets")
    for extra in sorted((SRC / "root").glob("*")):
        shutil.copy2(extra, OUT / extra.name)
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    digest = hashlib.sha256()
    for f in sorted((SRC / "assets").rglob("*")):
        if f.suffix in (".css", ".js"):
            digest.update(f.read_bytes())
    site["version"] = digest.hexdigest()[:8]

    base = (SRC / "templates" / "base.html").read_text(encoding="utf-8")
    pages = [load_page(p) for p in sorted((SRC / "pages").glob("*.html"))]
    apps = load_apps()
    pages.append(apps_index(apps))
    pages.extend(app_privacy(a) for a in apps)

    urls = []
    for meta, body in pages:
        target = out_path(meta["path"])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(meta, body, site, base), encoding="utf-8")
        if not meta.get("noindex"):
            urls.append(meta["path"])

    urls.sort()
    sitemap = "\n".join(f"  <url><loc>{site['base_url']}{u}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{sitemap}\n</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {site['base_url']}/sitemap.xml\n", encoding="utf-8")
    print(f"built {len(pages)} pages -> {OUT.relative_to(ROOT)}/ (assets v{site['version']})")
    return urls


def check() -> int:
    """Quality gates G1-G3 from RUNBOOK.md. Returns the number of problems."""
    problems: list[str] = []
    text_files = [p for p in OUT.rglob("*")
                  if p.suffix in (".html", ".css", ".js", ".svg", ".xml", ".txt", ".webmanifest")]

    # G1: every internal link and asset resolves.
    for page in OUT.rglob("*.html"):
        doc = page.read_text(encoding="utf-8")
        for ref in re.findall(r'(?:href|src)="(/[^"#?]*)', doc):
            target = out_path(ref)
            if not target.exists():
                problems.append(f"G1 {page.relative_to(OUT)}: broken link {ref}")
        for anchor in re.findall(r'href="/#([\w-]+)"', doc):
            if f'id="{anchor}"' not in (OUT / "index.html").read_text(encoding="utf-8"):
                problems.append(f"G1 {page.relative_to(OUT)}: missing anchor #{anchor}")
        if "{{" in doc:
            problems.append(f"G1 {page.relative_to(OUT)}: unfilled placeholder")

    # G2: nothing private, off-brand or unfinished is published.
    for path in text_files:
        doc = path.read_text(encoding="utf-8", errors="replace")
        low = doc.lower()
        for word in FORBIDDEN:
            if word in low:
                problems.append(f"G2 {path.relative_to(OUT)}: forbidden text '{word}'")
        visible = re.sub(r"<[^>]+>", " ", doc) if path.suffix == ".html" else ""
        for pattern in FORBIDDEN_WORDS:
            if re.search(pattern, visible):
                problems.append(f"G2 {path.relative_to(OUT)}: forbidden word {pattern}")
    for path in OUT.rglob("*"):
        if path.suffix in (".png", ".ico", ".woff2") and b"c2pa" in path.read_bytes():
            problems.append(f"G2 {path.relative_to(OUT)}: embedded provenance metadata")

    # G3: no third-party requests (privacy promise on the site).
    for path in text_files:
        if path.suffix not in (".html", ".css", ".js"):
            continue
        doc = path.read_text(encoding="utf-8")
        for ref in re.findall(r'(?:src|url\()\s*=?\s*["\']?(https?://[^"\')\s]+)', doc):
            problems.append(f"G3 {path.relative_to(OUT)}: third-party resource {ref}")
        for ref in re.findall(r'<link[^>]+href="(https?://[^"]+)"', doc):
            if 'rel="canonical"' not in doc[doc.find(ref) - 40:doc.find(ref)]:
                problems.append(f"G3 {path.relative_to(OUT)}: third-party link tag {ref}")

    for line in problems:
        print("FAIL", line)
    print("checks:", "all passed" if not problems else f"{len(problems)} problem(s)")
    return len(problems)


if __name__ == "__main__":
    build()
    if "--check" in sys.argv:
        sys.exit(1 if check() else 0)
