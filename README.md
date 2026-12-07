# janush.in — Janush Interiors website

Static site for Janush Interiors (a brand of Janush Ventures Pvt. Ltd.).

- `site/` — the published website (Cloudflare Pages output directory, no build step)
- `tools/` — generator: edit `tools/content.py` (copy, phone, email, address, areas) then run
  `python3 tools/site.py site tools/logo prod && cp tools/styles.css tools/main.js site/`
- Enquiry form posts to the Janush CRM (Supabase RPC `submit_public_incoming_lead`) → CRM "Incoming leads".

Before launch: replace `[PHONE]`, `[EMAIL]`, `[Street address]`, `[PIN]` in `tools/content.py`, rebuild, and remove the `pages.dev` noindex rule in `site/_headers` only if you want the preview domain indexed (keep it).
