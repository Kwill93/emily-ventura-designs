# Emily Ventura Designs — website

Three pages (home, portfolio, contact). Emily edits the words and photos herself in **Pages CMS**; every save rebuilds and republishes the site automatically, usually within two minutes.

## How it fits together

| Piece | What it is |
|---|---|
| `content/home.json` | Big photo, headline, tagline |
| `content/portfolio.json` | Meet Emily text and photo, and the ordered list of portfolio photos |
| `content/contact.json` | Email, phone, Instagram, location, contact-page text and photo, bottom strip |
| `assets/uploads/` | Original photos Emily uploads (any size; jpg, png, webp or heic) |
| `assets/site/` | Design files: CSS, JS, Sauvage font, logo, favicon. Emily cannot change these. |
| `tools/build.py` | Turns the content into pages in `_site/`, resizes photos and lays out the portfolio rows |
| `.pages.yml` | Tells Pages CMS which fields Emily sees |
| `.github/workflows/deploy.yml` | On every push to `main`, builds and publishes to GitHub Pages |
| `site.config.json` | `domain`: empty until her own domain is live; while empty, search engines are kept out |

The layout is fixed on purpose. Emily can change content, not design, so the site always looks the way she approved it.

Portfolio photos are grouped in the order Emily sets into rows of equal height: three portraits, two landscapes, or a mix. Nothing is cropped. A photo marked **full width** gets a row to itself.

## One-time setup (repository owner)

1. **Pages hosting.** In the repository, open Settings → Pages and set **Source: GitHub Actions**. Pages on a private repository needs GitHub Pro; on the free plan, make the repository public (everything in it is already public on the website).
2. **Editor.** Sign in at https://app.pagescms.org with GitHub, install the Pages CMS app on this repository, and open the project.
3. **Invite Emily.** In the project, open **Collaborators → Invite collaborator** and enter her email. She signs in with that email address; she doesn't need a GitHub account.
4. **Domain**, when ready:
   - In Settings → Pages, enter the domain (e.g. `emilyventuradesigns.com`) and follow GitHub's DNS instructions. GitHub's docs list the current IP addresses for the apex A records; `www` is a CNAME to `kwill93.github.io`.
   - Change **only** the website records (A / AAAA for `@`, CNAME for `www`). **Do not touch MX or TXT records**, which carry her email.
   - Once the domain loads, set `"domain": "emilyventuradesigns.com"` in `site.config.json` and push. That turns on search indexing, the sitemap and canonical links.
   - Turn on **Enforce HTTPS** in Settings → Pages once the certificate is issued.
5. **Font.** Check that Emily's Sauvage license allows web use outside Showit.

## Working on it locally

```bash
pip install pillow pillow-heif
```

```bash
python3 tools/build.py
```

```bash
python3 -m http.server 8000 --directory _site
```

See `EDITING-GUIDE.md` for Emily's instructions.
