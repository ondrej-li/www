# Reusable Spec Sheet Templates (`ondralinek.cz`)

This directory contains the shared HTML shell and partial fragments for the
**Precision Engineering Spec Sheet** design system used across `ondralinek.cz`
and its subdomains (`ai.ondralinek.cz`, `kcna.ondralinek.cz`, `dp.ondralinek.cz`).

## Shared Assets

- `css/spec.css` — Single shared stylesheet with all design tokens, hairline grid geometry, status pills, responsive table cards, and scoped dark command output drawer.
- `js/console.js` — Progressive-enhancement inline command bar (<120 lines, zero dependencies).
- `data/manifest.json` — Single structured manifest for site telemetry, identity, stack, and registered services.

## Adopting in a Subdomain (Go `html/template` or Static Site)

1. Copy or vendor `css/spec.css` (and optionally `js/console.js`).
2. Include the three structural partials:
   - `templates/_telemetry.html` — Top utility telemetry bar
   - `templates/_header.html` — Brand + bracketed `[01 // ...]` navigation bar
   - `templates/_footer.html` — Bottom compliance & copyright strip
3. Wrap page content inside `templates/base.html` (`<main id="main-content" class="spec-main"><div class="spec-container">...</div></main>`).
4. Keep the page light-mode (`#F4F5F3`); reserve `#16181A` strictly for `.console-output`.

## Rebuilding Static Pages Locally

```sh
python3 scripts/build.py
```

`scripts/build.py` uses only the Python standard library and regenerates
`index.html` and `dossier.html` from `data/manifest.json` and `templates/`.
