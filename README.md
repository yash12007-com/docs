## Yash12007 Docs
**Yash12007 Docs** is a centralised documentation system for all products, tools, and services built under the Yash12007 ecosystem.

---
Each page typically includes:

- Overview
- Features
- Technical details
- Installation guides
- API/usage references
- Media assets
- External links

---

## 🎨 Design Philosophy

This documentation site follows:

- Minimal dark UI
- Fast-loading static pages
- Mobile-first responsiveness
- SEO-first structure
- Clean typography and readability
- Developer-friendly formatting

---

## ⚙️ Tech Stack

Depending on the deployment version:

- HTML / CSS / JavaScript (static core)
- CDN-based assets
- Lightweight embeds (YouTube, media)
- JSON-LD structured data for SEO
- GitHub-based version control

---

## 🔍 SEO & Discoverability

All pages include:

- Meta descriptions
- Keyword optimization
- Open Graph tags
- Twitter card support
- Schema.org structured data (JSON-LD)
- Canonical URLs

---

## 📦 Deployment

This repository is deployed via:

- Custom domain: `docs.yash12007.com`
- CDN / static hosting (Vercel / custom server / Nginx setup)
- Automatic updates via GitHub push workflow (if enabled)

## 🌐 Localized builds

The site can be generated in English and the following Argos Translate locales:
Hindi (`hi`), Japanese (`ja`), French (`fr`), German (`de`),
Spanish (`es`), Portuguese (`pt`), Chinese Simplified (`zh-CN`), and Korean (`ko`).

Install the Python dependency and build all locale variants with:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple torch==2.7.1+cpu
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/build_translations.py
```

The build creates locale-prefixed static paths under `_site`, for example
`/hi/`, `/fr/sera/`, and `/zh-CN/metrica/`. Argos language packages are downloaded
and installed on the first build.

Preview the generated static site with:

```sh
make serve
```

GitHub Pages deployment is handled by `.github/workflows/deploy.yml`. In the
repository's **Settings → Pages**, set the build and deployment source to
**GitHub Actions**. Each push to `main` builds the locale pages before publishing
the `_site` artifact.

---

## 👤 Author

**Yash Bodhe**  
Founder of Yash12007

- Website: https://www.yash12007.com  
- Portfolio: https://yashbodhe.link  
- GitHub: https://github.com/Yash12007  

---

## 📌 Notes

- This repository is actively evolving
- Documentation structure may change over time
- New product docs are added continuously
- Designed for scalability across multiple projects

---

## 📜 License

All content in this repository belongs to **Yash12007** unless stated otherwise.

Unauthorised reproduction or redistribution is not permitted.

---

## ⚡ Future Improvements

Planned upgrades:

- Search system for docs
- Markdown-based content engine
- Versioned documentation support
- Interactive API testing pages
- Improved UI framework for docs rendering

---

> Built with precision. Designed for clarity. Powered by Yash12007.
