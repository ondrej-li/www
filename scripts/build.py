#!/usr/bin/env python3
"""
Zero-dependency static site builder for ondralinek.cz.

Reads data/manifest.json and templates/ to generate index.html and dossier.html
so that the server-rendered HTML directory table, infrastructure specs, and the
embedded JSON manifest consumed by js/console.js stay 100% in sync.
"""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "data" / "manifest.json"
TEMPLATES_DIR = ROOT / "templates"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def render_template(template: str, tokens: dict[str, str]) -> str:
    output = template
    for key, value in tokens.items():
        output = output.replace(f"{{{{{key}}}}}", value)
    return output


def build_directory_rows(services: list[dict]) -> str:
    rows = []
    for svc in services:
        tone = svc.get("statusTone", "active")
        pill_class = f"status-pill status-pill--{html.escape(tone)}"
        rel_attr = ' rel="noopener noreferrer"' if svc.get("external") else ""
        arrow_svg = (
            '<svg class="icon-ext" width="10" height="10" viewBox="0 0 10 10" aria-hidden="true">'
            '<path d="M2 8L8 2M8 2H3.5M8 2V6.5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>'
        )
        row = (
            "            <tr>\n"
            f'              <td class="col-ref" data-label="REF">{html.escape(svc["ref"])}</td>\n'
            f'              <td class="col-domain" data-label="RESOURCE / DOMAIN">{html.escape(svc["domain"])}</td>\n'
            f'              <td class="col-status" data-label="STATUS"><span class="{pill_class}">[ {html.escape(svc["status"])} ]</span></td>\n'
            f'              <td class="col-stack" data-label="CORE STACK / TAGS">{html.escape(svc["stack"])}</td>\n'
            f'              <td class="col-desc" data-label="DESCRIPTION">{html.escape(svc["description"])}</td>\n'
            f'              <td class="col-link" data-label="LINK"><a class="action-link" href="{html.escape(svc["url"])}"{rel_attr}>[ {html.escape(svc["linkLabel"])} {arrow_svg} ]</a></td>\n'
            "            </tr>"
        )
        rows.append(row)
    return "\n".join(rows)


def build_infra_cells(specs: list[dict]) -> str:
    cells = []
    for item in specs:
        cell = (
            '          <div class="spec-cell">\n'
            f'            <h3 class="spec-cell__heading">{html.escape(item["code"])}</h3>\n'
            f'            <p class="spec-cell__body">{html.escape(item["body"])}</p>\n'
            "          </div>"
        )
        cells.append(cell)
    return "\n".join(cells)


def build_page(
    manifest: dict,
    *,
    output_name: str,
    body_template: str,
    page_title: str,
    page_description: str,
    page_canonical: str,
    active_nav: str,
    extra_scripts: str = "",
) -> None:
    site = manifest["site"]
    base_tpl = read_text(TEMPLATES_DIR / "base.html")
    telemetry_tpl = read_text(TEMPLATES_DIR / "_telemetry.html")
    header_tpl = read_text(TEMPLATES_DIR / "_header.html")
    footer_tpl = read_text(TEMPLATES_DIR / "_footer.html")
    body_tpl = read_text(TEMPLATES_DIR / body_template)

    common_tokens = {
        "SITE_DOMAIN": html.escape(site["domain"]),
        "SITE_SUBTITLE": html.escape(site["subtitle"]),
        "SITE_COORDS": html.escape(site["coordinates"]),
        "SITE_REV": html.escape(site["revision"]),
        "SITE_TZ": html.escape(site["timezone"]),
        "SITE_BUILD": html.escape(site["build"]),
        "SITE_SEC": html.escape(site["security"]),
        "SITE_STATUS": html.escape(site["status"]),
        "SITE_COFFEE": html.escape(site["coffee"]),
        "SITE_ESTABLISHED": html.escape(site["established"]),
        "HOME_HREF": "index.html",
        "NAV_INDEX_HREF": "index.html",
        "NAV_PROJECTS_HREF": "index.html#directory",
        "NAV_INFRA_HREF": "index.html#infrastructure",
        "NAV_DOSSIER_HREF": "dossier.html",
        "NAV_INDEX_CURRENT": ' aria-current="page"' if active_nav == "index" else "",
        "NAV_PROJECTS_CURRENT": ' aria-current="page"' if active_nav == "projects" else "",
        "NAV_INFRA_CURRENT": ' aria-current="page"' if active_nav == "infra" else "",
        "NAV_DOSSIER_CURRENT": ' aria-current="page"' if active_nav == "dossier" else "",
    }

    telemetry_html = render_template(telemetry_tpl, common_tokens)
    header_html = render_template(header_tpl, common_tokens)
    footer_html = render_template(footer_tpl, common_tokens)

    body_tokens = {
        **common_tokens,
        "DIRECTORY_ROWS": build_directory_rows(manifest["services"]),
        "INFRA_CELLS": build_infra_cells(manifest["infrastructureSpecs"]),
    }
    main_content = render_template(body_tpl, body_tokens)

    final_html = render_template(
        base_tpl,
        {
            "PAGE_TITLE": html.escape(page_title),
            "PAGE_DESCRIPTION": html.escape(page_description),
            "PAGE_CANONICAL": html.escape(page_canonical),
            "ASSET_PREFIX": "",
            "TELEMETRY_HTML": telemetry_html.rstrip(),
            "HEADER_HTML": header_html.rstrip(),
            "MAIN_CONTENT": main_content.rstrip(),
            "FOOTER_HTML": footer_html.rstrip(),
            "EXTRA_SCRIPTS": extra_scripts.rstrip(),
        },
    )

    out_path = ROOT / output_name
    out_path.write_text(final_html, encoding="utf-8")
    print(f"wrote {out_path.relative_to(ROOT)} ({len(final_html)} bytes)")


def main() -> None:
    manifest = json.loads(read_text(MANIFEST_PATH))
    # Embed manifest JSON safely (escape </ to prevent script tag breakout)
    safe_json = json.dumps(manifest, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    index_scripts = (
        f'  <script type="application/json" id="site-manifest">{safe_json}</script>\n'
        '  <script src="js/console.js" defer></script>'
    )

    build_page(
        manifest,
        output_name="index.html",
        body_template="index.body.html",
        page_title="ondralinek.cz — Backend & Security Engineering",
        page_description=(
            "Ondřej Línek — Senior Backend & Security Engineer. Go backend services, "
            "PostgreSQL schema architecture, applied cryptography, and self-hosted Linux infrastructure."
        ),
        page_canonical="https://me.ondralinek.cz/",
        active_nav="index",
        extra_scripts=index_scripts,
    )

    build_page(
        manifest,
        output_name="dossier.html",
        body_template="dossier.body.html",
        page_title="Dossier — ondralinek.cz",
        page_description=(
            "Engineering dossier, production experience, consulting terms, and contact details "
            "for Ondřej Línek."
        ),
        page_canonical="https://me.ondralinek.cz/dossier.html",
        active_nav="dossier",
    )


if __name__ == "__main__":
    main()
