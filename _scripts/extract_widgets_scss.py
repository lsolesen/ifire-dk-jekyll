#!/usr/bin/env python3
"""
Udtrækker og konsoliderer <style> og statiske style="" fra _includes/*.html
til _sass/widgets.scss (klar til @use "widgets"; i assets/css/main.scss)
med fuld Minimal Craft Light/Dark Mode.
"""
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INCLUDES_DIR = ROOT / "_includes"
SASS_OUT = ROOT / "_sass" / "widgets.scss"
MAIN_SCSS = ROOT / "assets" / "css" / "main.scss"

# Filer der ikke skal behandles (tema-overrides, tomme/tekst-includes osv.)
SKIP_FILES = {
    "adsense.html", "after-article-content.html", "archive-teaser-images.html",
    "breadcrumbs.html", "buymeacoffee.html", "calculator-okonomisk-uafhaengighed.html",
    "cta-redirect", "deal", "disclaimer.md", "disclosure.html", "faq.html",
    "feature_row", "fond-skat-kort.html", "page__date_DEPRECATED.html",
    "pinterest", "rating", "schema.html", "seo.html", "social-share.html", "video",
}

# De 6 identiske *cal-dashboards, som smeltes sammen til én @each-blok i Sass
UNIFIED_CAL_FILES = {
    "alternativomkostning-beregner.html",
    "emergency-fund-beregner.html",
    "fire-barista-beregner.html",
    "fire-coast-beregner.html",
    "krise-runway-beregner.html",
    "latte-factor-beregner.html",
}

AUTO_CALC_MAP = {
    "bilsyn-beregner.html": "if-auto-calc--bilsyn",
    "gomore-beregner.html": "if-auto-calc--gomore",
    "tco-beregner.html": "if-auto-calc--tco",
}

SHORT_PREFIX_MAP = {
    "alternativomkostning-beregner": "ao",
    "bilsyn-beregner": "bilsyn",
    "boligberegner": "bolig",
    "borneinvest-guide": "biguid",
    "calculator-inflation-forbrugerindeks": "hinf",
    "calculator-inflation": "inf",
    "depottype-kort": "dtk",
    "emergency-fund-beregner": "ef",
    "fire-barista-beregner-simpel": "bflite",
    "fire-barista-beregner": "bf",
    "fire-beregner-sammenlign": "fires",
    "fire-beregner": "fire",
    "fire-coast-beregner": "cf",
    "fire-opsparingsrate-beregner-sammenlign": "mmms",
    "fire-opsparingsrate-beregner": "mmm",
    "fond-evaluering": "fval",
    "fond-oplysninger": "fond",
    "fond-sammenlign": "matrix",
    "fonde-tabel": "ftab",
    "forbrugsomregner": "fc",
    "gomore-beregner": "gomore",
    "investeringsbehov": "behov",
    "investeringskort": "ikort",
    "investeringstidslinje": "tl",
    "krise-runway-beregner": "kr",
    "lagerskat-vs-realisation": "lager",
    "latte-factor-beregner": "lf",
    "lead-magnet": "lead",
    "loen-beregner-sammenlign": "lcalc",
    "loen-beregner": "dbcal",
    "omkostninger-effekt": "omk",
    "reel-timeloen-sammenlign": "rtls",
    "reel-timeloen": "rtl",
    "renters-rente-sammenlign": "rrs",
    "renters-rente": "rr",
    "signup": "signup",
    "skatteberegner": "skat",
    "spar-beregner": "spar",
    "tco-beregner": "tco",
}

# Farve-normalisering til Minimal Craft (--mc-*) og finans-tokens (--if-*)
BG_TOKEN_MAP = {
    "#ffffff": "var(--mc-surface-elevated, #ffffff)",
    "#fff": "var(--mc-surface-elevated, #ffffff)",
    "white": "var(--mc-surface-elevated, #ffffff)",
    "#f8fafc": "var(--mc-surface, #f8fafc)",
    "#f9fafb": "var(--mc-surface, #f8fafc)",
    "#fafafa": "var(--mc-surface, #f8fafc)",
    "#f1f5f9": "var(--mc-surface-muted, #f1f5f9)",
    "#f3f4f6": "var(--mc-surface-muted, #f1f5f9)",
    "#e2e8f0": "var(--mc-border, #e2e8f0)",
    "#cbd5e1": "var(--mc-border-strong, #cbd5e1)",
    "#eff6ff": "var(--if-blue-soft)",
    "#f0f9ff": "var(--if-blue-soft)",
    "#e0f2fe": "var(--if-blue-soft)",
    "#dbeafe": "var(--if-blue-soft)",
    "#f0fdf4": "var(--if-green-soft)",
    "#dcfce7": "var(--if-green-soft)",
    "#ecfdf5": "var(--if-green-soft)",
    "#d1fae5": "var(--if-green-soft)",
    "#fef2f2": "var(--if-red-soft)",
    "#fee2e2": "var(--if-red-soft)",
    "#fff1f2": "var(--if-red-soft)",
    "#fffbeb": "var(--if-amber-soft)",
    "#fef3c7": "var(--if-amber-soft)",
    "#fffdec": "var(--if-amber-soft)",
    "#fefce8": "var(--if-amber-soft)",
    "#fff7ed": "var(--if-amber-soft)",
    "#ffedd5": "var(--if-amber-soft)",
    "#f0fdfa": "var(--if-teal-soft)",
    "#ccfbf1": "var(--if-teal-soft)",
    "#e0e7ff": "var(--if-indigo-soft)",
    "#eef2ff": "var(--if-indigo-soft)",
    "#f3e8ff": "var(--if-purple-soft)",
    "#faf5ff": "var(--if-purple-soft)",
}

TEXT_TOKEN_MAP = {
    "#0f172a": "var(--mc-heading, #0f172a)",
    "#111827": "var(--mc-heading, #0f172a)",
    "#000000": "var(--mc-heading, #0f172a)",
    "#000": "var(--mc-heading, #0f172a)",
    "#1e293b": "var(--mc-text, #1e293b)",
    "#334155": "var(--mc-text, #1e293b)",
    "#374151": "var(--mc-text, #1e293b)",
    "#475569": "var(--mc-text-muted, #475569)",
    "#64748b": "var(--mc-text-muted, #475569)",
    "#6b7280": "var(--mc-text-muted, #475569)",
    "#1e40af": "var(--if-blue-text)",
    "#1d4ed8": "var(--if-blue-text)",
    "#1e3a8a": "var(--if-blue-text)",
    "#0369a1": "var(--if-blue-text)",
    "#2563eb": "var(--if-blue-accent)",
    "#166534": "var(--if-green-text)",
    "#15803d": "var(--if-green-text)",
    "#14532d": "var(--if-green-text)",
    "#065f46": "var(--if-green-text)",
    "#047857": "var(--if-green-text)",
    "#16a34a": "var(--if-green-text)",
    "#059669": "var(--if-green-text)",
    "#10b981": "var(--if-green-text)",
    "#008000": "var(--if-green-text)",
    "#991b1b": "var(--if-red-text)",
    "#b91c1c": "var(--if-red-text)",
    "#7f1d1d": "var(--if-red-text)",
    "#dc2626": "var(--if-red-text)",
    "#ef4444": "var(--if-red-text)",
    "#92400e": "var(--if-amber-text)",
    "#b45309": "var(--if-amber-text)",
    "#854d0e": "var(--if-amber-text)",
    "#78350f": "var(--if-amber-text)",
    "#c2410c": "var(--if-amber-text)",
    "#9a3412": "var(--if-amber-text)",
    "#d97706": "var(--if-amber-text)",
    "#115e59": "var(--if-teal-text)",
    "#0f766e": "var(--if-teal-text)",
    "#0d9488": "var(--if-teal-text)",
    "#312e81": "var(--if-indigo-text)",
    "#4338ca": "var(--if-indigo-text)",
    "#4f46e5": "var(--if-indigo-text)",
    "#6366f1": "var(--if-indigo-text)",
    "#6b21a8": "var(--if-purple-text)",
    "#7e22ce": "var(--if-purple-text)",
    "#581c87": "var(--if-purple-text)",
}

BORDER_HEX_MAP = {
    "#e2e8f0": "var(--mc-border, #e2e8f0)",
    "#e5e7eb": "var(--mc-border, #e2e8f0)",
    "#f1f5f9": "var(--mc-border, #e2e8f0)",
    "#f3f4f6": "var(--mc-border, #e2e8f0)",
    "#cbd5e1": "var(--mc-border-strong, #cbd5e1)",
    "#d1d5db": "var(--mc-border-strong, #cbd5e1)",
    "#bfdbfe": "var(--if-blue-border)",
    "#bae6fd": "var(--if-blue-border)",
    "#93c5fd": "var(--if-blue-border)",
    "#bbf7d0": "var(--if-green-border)",
    "#86efac": "var(--if-green-border)",
    "#a7f3d0": "var(--if-green-border)",
    "#fecaca": "var(--if-red-border)",
    "#fca5a5": "var(--if-red-border)",
    "#fee2e2": "var(--if-red-border)",
    "#fde68a": "var(--if-amber-border)",
    "#fef08a": "var(--if-amber-border)",
    "#fed7aa": "var(--if-amber-border)",
    "#ffedd5": "var(--if-amber-border)",
    "#99f6e4": "var(--if-teal-border)",
    "#c7d2fe": "var(--if-indigo-border)",
    "#e9d5ff": "var(--if-purple-border)",
}

BASE_WIDGETS_SCSS = """// ==========================================================================
// iFire Financial Widgets & Calculators — Minimal Craft Light & Dark Mode
// Importeres i assets/css/main.scss via: @use "widgets";
// ==========================================================================

:root {
  --if-blue-accent: #2563eb;
  --if-blue-text: #1e40af;
  --if-blue-soft: color-mix(in oklch, #2563eb 10%, var(--mc-bg, #ffffff));
  --if-blue-border: color-mix(in oklch, #2563eb 28%, var(--mc-border, #e2e8f0));

  --if-green-text: #15803d;
  --if-green-soft: color-mix(in oklch, #16a34a 11%, var(--mc-bg, #ffffff));
  --if-green-border: color-mix(in oklch, #16a34a 30%, var(--mc-border, #e2e8f0));

  --if-red-text: #b91c1c;
  --if-red-soft: color-mix(in oklch, #dc2626 10%, var(--mc-bg, #ffffff));
  --if-red-border: color-mix(in oklch, #dc2626 28%, var(--mc-border, #e2e8f0));

  --if-amber-text: #b45309;
  --if-amber-soft: color-mix(in oklch, #f59e0b 14%, var(--mc-bg, #ffffff));
  --if-amber-border: color-mix(in oklch, #f59e0b 34%, var(--mc-border, #e2e8f0));

  --if-teal-text: #0f766e;
  --if-teal-soft: color-mix(in oklch, #0d9488 11%, var(--mc-bg, #ffffff));
  --if-teal-border: color-mix(in oklch, #0d9488 30%, var(--mc-border, #e2e8f0));

  --if-indigo-text: #4338ca;
  --if-indigo-soft: color-mix(in oklch, #4f46e5 11%, var(--mc-bg, #ffffff));
  --if-indigo-border: color-mix(in oklch, #4f46e5 28%, var(--mc-border, #e2e8f0));

  --if-purple-text: #6b21a8;
  --if-purple-soft: color-mix(in oklch, #9333ea 11%, var(--mc-bg, #ffffff));
  --if-purple-border: color-mix(in oklch, #9333ea 28%, var(--mc-border, #e2e8f0));
}

:root[data-theme="dark"] {
  --if-blue-accent: #60a5fa;
  --if-blue-text: #93c5fd;
  --if-blue-soft: color-mix(in oklch, #3b82f6 18%, var(--mc-surface-elevated, #172033));
  --if-blue-border: color-mix(in oklch, #60a5fa 34%, var(--mc-border, #1e293b));

  --if-green-text: #4ade80;
  --if-green-soft: color-mix(in oklch, #22c55e 16%, var(--mc-surface-elevated, #172033));
  --if-green-border: color-mix(in oklch, #4ade80 32%, var(--mc-border, #1e293b));

  --if-red-text: #f87171;
  --if-red-soft: color-mix(in oklch, #ef4444 16%, var(--mc-surface-elevated, #172033));
  --if-red-border: color-mix(in oklch, #f87171 32%, var(--mc-border, #1e293b));

  --if-amber-text: #fcd34d;
  --if-amber-soft: color-mix(in oklch, #f59e0b 18%, var(--mc-surface-elevated, #172033));
  --if-amber-border: color-mix(in oklch, #fbbf24 34%, var(--mc-border, #1e293b));

  --if-teal-text: #2dd4bf;
  --if-teal-soft: color-mix(in oklch, #14b8a6 16%, var(--mc-surface-elevated, #172033));
  --if-teal-border: color-mix(in oklch, #2dd4bf 32%, var(--mc-border, #1e293b));

  --if-indigo-text: #a5b4fc;
  --if-indigo-soft: color-mix(in oklch, #6366f1 18%, var(--mc-surface-elevated, #172033));
  --if-indigo-border: color-mix(in oklch, #818cf8 34%, var(--mc-border, #1e293b));

  --if-purple-text: #d8b4fe;
  --if-purple-soft: color-mix(in oklch, #a855f7 18%, var(--mc-surface-elevated, #172033));
  --if-purple-border: color-mix(in oklch, #c084fc 34%, var(--mc-border, #1e293b));
}

// --------------------------------------------------------------------------
// 1. FÆLLES NUMMER-INPUT RESET (Erstatter 19 duplikerede *-clean-input blokke)
// --------------------------------------------------------------------------
[class*="clean-input"],
[class*="input-clean"] {
  &::-webkit-outer-spin-button,
  &::-webkit-inner-spin-button {
    -webkit-appearance: none;
    margin: 0;
  }

  &[type="number"] {
    -moz-appearance: textfield;
    appearance: textfield;
  }
}

// --------------------------------------------------------------------------
// 2. FORENET *CAL DASHBOARD-FAMILIE (aocal, efcal, bfcal, cfcal, krcal, lfcal)
// --------------------------------------------------------------------------
$if-cal-themes: (
  "aocal": ("indigo", var(--if-indigo-text), var(--if-indigo-soft), var(--if-indigo-border)),
  "efcal": ("teal",   var(--if-teal-text),   var(--if-teal-soft),   var(--if-teal-border)),
  "bfcal": ("blue",   var(--if-blue-accent), var(--if-blue-soft),   var(--if-blue-border)),
  "cfcal": ("blue",   var(--if-blue-accent), var(--if-blue-soft),   var(--if-blue-border)),
  "krcal": ("red",    var(--if-red-text),    var(--if-red-soft),    var(--if-red-border)),
  "lfcal": ("amber",  var(--if-amber-text),  var(--if-amber-soft),  var(--if-amber-border))
);

@each $p, $cfg in $if-cal-themes {
  $ dummy: null;
}
"""

# Rens @each-blokken præcist uden ubrugte variabler:
BASE_WIDGETS_SCSS = BASE_WIDGETS_SCSS.split("$if-cal-themes:")[0] + """$if-cal-themes: (
  "aocal": (var(--if-indigo-text), var(--if-indigo-soft), var(--if-indigo-border)),
  "efcal": (var(--if-teal-text),   var(--if-teal-soft),   var(--if-teal-border)),
  "bfcal": (var(--if-blue-accent), var(--if-blue-soft),   var(--if-blue-border)),
  "cfcal": (var(--if-blue-accent), var(--if-blue-soft),   var(--if-blue-border)),
  "krcal": (var(--if-red-text),    var(--if-red-soft),    var(--if-red-border)),
  "lfcal": (var(--if-amber-text),  var(--if-amber-soft),  var(--if-amber-border))
);

@use "sass:list";

@each $p, $tokens in $if-cal-themes {
  $accent: list.nth($tokens, 1);
  $soft:   list.nth($tokens, 2);
  $border: list.nth($tokens, 3);

  .#{$p}-full-wrapper {
    background-color: var(--mc-surface-elevated, #ffffff);
    border: 1px solid var(--mc-border, #e2e8f0);
    border-radius: 12px;
    padding: 16px;
    font-family: var(--mc-font-sans, system-ui, -apple-system, sans-serif);
    color: var(--mc-text, #1e293b);
    margin: 24px 0;
    width: 100%;
    max-width: 100%;
    box-sizing: border-box;
    box-shadow: var(--mc-shadow-sm);
  }

  .#{$p}-inputs-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-bottom: 14px;
  }

  .#{$p}-input-group-box {
    background: var(--mc-surface, #f8fafc);
    border: 1px solid var(--mc-border, #e2e8f0);
    padding: 12px;
    border-radius: 8px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .#{$p}-group-title {
    font-size: 10px;
    font-weight: 800;
    color: #{$accent};
    text-transform: uppercase;
    letter-spacing: 0.05em;
    border-bottom: 1px solid var(--mc-border, #e2e8f0);
    padding-bottom: 3px;
    margin-bottom: 2px;
  }

  .#{$p}-field {
    display: flex;
    flex-direction: column;

    label {
      font-weight: 700;
      margin-bottom: 2px;
      font-size: 11px;
      color: var(--mc-text-muted, #475569);
    }
  }

  .#{$p}-input-box {
    position: relative;
    display: flex;
    align-items: center;

    input,
    select {
      width: 100% !important;
      padding: 4px 32px 4px 8px;
      border: 1px solid var(--mc-border-strong, #cbd5e1);
      border-radius: 5px;
      box-sizing: border-box;
      font-size: 13px;
      font-weight: 700;
      color: var(--mc-heading, #0f172a);
      background: var(--mc-bg, #ffffff);
      outline: none;
      height: 30px;
    }

    span {
      position: absolute;
      right: 10px;
      font-size: 10px;
      font-weight: 700;
      color: #94a3b8;
      pointer-events: none;
    }
  }

  .#{$p}-stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin-bottom: 16px;
  }

  .#{$p}-stat-tile {
    border-radius: 6px;
    padding: 8px 12px;
    background: var(--mc-surface, #f8fafc);
    border: 1px solid var(--mc-border, #e2e8f0);
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .#{$p}-stat-title {
    font-size: 9px;
    font-weight: 700;
    color: var(--mc-text-muted, #64748b);
    text-transform: uppercase;
    margin-bottom: 2px;
    letter-spacing: 0.02em;
  }

  .#{$p}-stat-value {
    font-size: 14px;
    font-weight: 800;
    color: var(--mc-heading, #0f172a);
    line-height: 1.2;
  }

  .#{$p}-chart-panel {
    min-height: 280px;
    background: var(--mc-surface, #f8fafc);
    border-radius: 8px;
    padding: 12px;
    border: 1px solid var(--mc-border, #e2e8f0);
    margin-bottom: 12px;
  }

  .#{$p}-info-box {
    border-radius: 8px;
    padding: 14px;
    font-size: 13.5px;
    line-height: 1.5;
    color: #{$accent};
    background-color: #{$soft};
    border: 1px solid #{$border};
  }
}

.efcal-stats-grid,
.lfcal-inputs-grid {
  grid-template-columns: repeat(2, 1fr);
}

@media (max-width: 768px) {
  .aocal-stats-grid, .efcal-stats-grid, .bfcal-stats-grid,
  .cfcal-stats-grid, .krcal-stats-grid, .lfcal-stats-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 820px) {
  .aocal-inputs-grid, .efcal-inputs-grid, .bfcal-inputs-grid,
  .cfcal-inputs-grid, .krcal-inputs-grid, .lfcal-inputs-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }
}
"""
# Bemærk: @use "sass:list"; skal stå allerøverst i filen i Dart Sass!
BASE_WIDGETS_SCSS = '@use "sass:list";\n\n' + BASE_WIDGETS_SCSS.replace('@use "sass:list";\n\n', '')


def normalize_decl_colors(prop: str, val: str, is_form_control: bool = False) -> str:
    pl = prop.strip().lower()
    vc = val.strip()
    important = ""
    if vc.lower().endswith("!important"):
        important = " !important"
        vc = vc[:-10].strip()
    vl = vc.lower()

    if "var(" in vl:
        return vc + important

    if pl in ("background", "background-color"):
        if is_form_control and vl in ("#fff", "#ffffff", "white"):
            return "var(--mc-bg, #ffffff)" + important
        if vl in BG_TOKEN_MAP:
            return BG_TOKEN_MAP[vl] + important
    elif pl == "color":
        if vl in TEXT_TOKEN_MAP:
            return TEXT_TOKEN_MAP[vl] + important
    elif pl.startswith("border"):
        vc = re.sub(
            r"#[0-9a-fA-F]{3,6}\b",
            lambda m: BORDER_HEX_MAP.get(m.group(0).lower(), m.group(0)),
            vc,
        )
        return vc + important

    return vc + important


def upgrade_css_block_colors(css_text: str) -> str:
    # Fjern duplikerede spinner-reset regler (håndteres globalt i sektion 1)
    css_text = re.sub(
        r"[^{}]*(?:clean-input|input-clean)::-webkit-(?:outer|inner)-spin-button[^{]*\{[^}]*\}",
        "",
        css_text,
        flags=re.S,
    )
    css_text = re.sub(
        r"[^{}]*(?:clean-input|input-clean)\[type=['\"]?number['\"]?\][^{]*\{[^}]*\}",
        "",
        css_text,
        flags=re.S,
    )

    def repl_rule_body(match: re.Match) -> str:
        selector = match.group(1)
        body = match.group(2)
        if selector.strip().startswith("@"):
            return match.group(0)
        is_ctrl = bool(re.search(r"\b(?:input|select|textarea)\b", selector, re.I))
        out_decls = []
        for raw_d in body.split(";"):
            d = raw_d.strip()
            if not d:
                continue
            if ":" not in d:
                out_decls.append(d)
                continue
            p, v = d.split(":", 1)
            nv = normalize_decl_colors(p, v, is_form_control=is_ctrl)
            out_decls.append(f"{p.strip()}: {nv}")
        if not out_decls:
            return ""
        return f"{selector}{{ " + "; ".join(out_decls) + "; }"

    # Opgradér inderste deklarationsblokke (virker både i top-level og inde i @media)
    return re.sub(r"([^{};]+)\{([^{}]+)\}", repl_rule_body, css_text)


def scope_depottype_css(css_text: str) -> str:
    def repl_sel(m: re.Match) -> str:
        raw_hdr = m.group(1)
        if raw_hdr.strip().startswith("@"):
            return m.group(0)
        scoped = []
        for s in raw_hdr.split(","):
            st = s.strip()
            if not st:
                continue
            if st.startswith(".dtk-card"):
                scoped.append(st.replace(".dtk-card", ".dtk-card.dtk-card--compact", 1))
            elif st.startswith(".dtk-theme-"):
                scoped.append(".dtk-card--compact" + st)
            else:
                scoped.append(".dtk-card--compact " + st)
        return ", ".join(scoped) + " {"
    return re.sub(r"([^{}@;]+)\{", repl_sel, css_text)


def upgrade_script_colors(script_chunk: str) -> str:
    js_color_swaps = [
        ('"#f0fdf4"', '"var(--if-green-soft)"'), ("'#f0fdf4'", "'var(--if-green-soft)'"),
        ('"#bbf7d0"', '"var(--if-green-border)"'), ("'#bbf7d0'", "'var(--if-green-border)'"),
        ('"#fef2f2"', '"var(--if-red-soft)"'), ("'#fef2f2'", "'var(--if-red-soft)'"),
        ('"#fee2e2"', '"var(--if-red-border)"'), ("'#fee2e2'", "'var(--if-red-border)'"),
        ('"#fca5a5"', '"var(--if-red-border)"'), ("'#fca5a5'", "'var(--if-red-border)'"),
        ('"#eff6ff"', '"var(--if-blue-soft)"'), ("'#eff6ff'", "'var(--if-blue-soft)'"),
        ('"#bfdbfe"', '"var(--if-blue-border)"'), ("'#bfdbfe'", "'var(--if-blue-border)'"),
        ('"#fff7ed"', '"var(--if-amber-soft)"'), ("'#fff7ed'", "'var(--if-amber-soft)'"),
        ('"#ffedd5"', '"var(--if-amber-border)"'), ("'#ffedd5'", "'var(--if-amber-border)'"),
        ('"#f1f5f9"', '"var(--mc-surface-muted)"'), ("'#f1f5f9'", "'var(--mc-surface-muted)'"),
        ('"#1e293b"', '"var(--mc-heading)"'), ("'#1e293b'", "'var(--mc-heading)'"),
        ('"#334155"', '"var(--mc-text)"'), ("'#334155'", "'var(--mc-text)'"),
        ("1px solid #e2e8f0", "1px solid var(--mc-border)"),
        ("1px solid #f1f5f9", "1px solid var(--mc-border)"),
        ("color: #334155", "color: var(--mc-text)"),
        ("color: #1e40af", "color: var(--if-blue-text)"),
        ("color: #166534", "color: var(--if-green-text)"),
        ("color:#c2410c", "color: var(--if-amber-text)"),
        ("color:#b45309", "color: var(--if-amber-text)"),
    ]
    out = script_chunk
    for old, new in js_color_swaps:
        out = out.replace(old, new)
    return out


def role_suffix_for_tag(tag: str) -> str:
    t = tag.lower()
    if t in ("h1", "h2", "h3", "h4", "h5", "h6"):
        return "heading"
    if t in ("input", "select", "textarea"):
        return "ctrl"
    if t == "label":
        return "label"
    if t in ("table", "thead", "tbody", "tr", "th", "td"):
        return t
    if t == "button":
        return "btn"
    if t == "canvas":
        return "canvas"
    if t in ("span", "strong", "small", "em", "p"):
        return "txt"
    return "box"


# Liquid-sikker HTML åbningstag-matcher
OPEN_TAG_RE = re.compile(
    r'<([a-zA-Z][a-zA-Z0-9-]*)(\s(?:[^>"\'{]|"[^"]*"|\'[^\']*\'|\{%.*?%\}|\{\{.*?\}\}|\{)*?)(\s*/?)>',
    re.S,
)


def add_class_to_attrs(attrs: str, new_cls: str) -> str:
    cm = re.search(r'\bclass="([^"]*)"', attrs)
    if cm:
        val = cm.group(1)
        tokens = val.split()
        if new_cls not in tokens:
            sep = "" if (not val or val.endswith(" ")) else " "
            val = f"{val}{sep}{new_cls}"
        return attrs[: cm.start()] + f'class="{val}"' + attrs[cm.end() :]
    return f' class="{new_cls}"' + attrs


def process_includes():
    extracted_scss_sections = []
    files_updated = 0
    style_tags_removed = 0
    inline_attrs_extracted = 0

    for path in sorted(INCLUDES_DIR.glob("*.html")):
        fname = path.name
        if fname in SKIP_FILES:
            continue

        orig = path.read_text(encoding="utf-8")
        text = orig
        stem = path.stem
        pfx = SHORT_PREFIX_MAP.get(stem, re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-"))

        file_css_rules = []

        # 1. Tilføj scoping-klasser på bil-beregnere og depottype-kort før udtræk
        if fname in AUTO_CALC_MAP:
            mod_cls = AUTO_CALC_MAP[fname]
            text = re.sub(
                r'(<div\b[^>]*\bid="\{\{\s*calc_id\s*\}\}-container"[^>]*)(>)',
                lambda m: add_class_to_attrs(m.group(1), f"if-auto-calc {mod_cls}") + m.group(2),
                text,
                count=1,
            )
        elif fname == "depottype-kort.html":
            text = text.replace(
                'class="dtk-card {{ theme_class }}"',
                'class="dtk-card dtk-card--compact {{ theme_class }}"',
            )

        # 2. Udtræk <style>...</style>
        style_blocks = re.findall(r"<style\b[^>]*>(.*?)</style>", text, flags=re.S | re.I)
        if style_blocks:
            style_tags_removed += len(style_blocks)
            text = re.sub(r"\s*<style\b[^>]*>.*?</style>\s*", "\n", text, flags=re.S | re.I)

            if fname not in UNIFIED_CAL_FILES:
                raw_css = "\n".join(style_blocks)
                if fname in AUTO_CALC_MAP:
                    mod_cls = AUTO_CALC_MAP[fname]
                    raw_css = re.sub(
                        r"#\{\{\s*calc_id\s*\}\}-container",
                        f".if-auto-calc.{mod_cls}",
                        raw_css,
                    )
                elif fname == "depottype-kort.html":
                    raw_css = scope_depottype_css(raw_css)

                cleaned_css = upgrade_css_block_colors(raw_css).strip()
                if cleaned_css:
                    file_css_rules.append(cleaned_css)

        # 3. Opdel i <script> / Liquid-kommentarer vs. ren HTML, og udtræk statiske style=""
        inline_rule_cache = {}
        role_counters = {}

        chunks = re.split(
            r"(<script\b[^>]*>.*?</script>|\{%[-\s]*comment[-\s]*%\}.*?\{%[-\s]*endcomment[-\s]*%\})",
            text,
            flags=re.S | re.I,
        )

        new_chunks = []
        for idx, chunk in enumerate(chunks):
            if idx % 2 == 1:
                if chunk.lower().startswith("<script"):
                    new_chunks.append(upgrade_script_colors(chunk))
                else:
                    new_chunks.append(chunk)
                continue

            def repl_html_tag(m: re.Match) -> str:
                nonlocal inline_attrs_extracted
                tag_name, attrs, close_slash = m.group(1), m.group(2), m.group(3)
                st_m = re.search(r'\sstyle="([^"]*)"', attrs)
                if not st_m:
                    return m.group(0)

                raw_style = st_m.group(1).strip()
                if not raw_style:
                    return f"<{tag_name}{attrs[:st_m.start()]}{attrs[st_m.end():]}{close_slash}>"

                # Rør ikke tags hvor Liquid styrer selve style-attributten
                if "{{" in raw_style or "{%" in raw_style or "{%" in attrs[max(0, st_m.start() - 25) : st_m.end() + 15]:
                    return m.group(0)

                is_ctrl = tag_name.lower() in ("input", "select", "textarea")
                kept_inline = []
                extracted_decls = []

                for raw_d in raw_style.split(";"):
                    d = raw_d.strip()
                    if not d or ":" not in d:
                        continue
                    p, v = d.split(":", 1)
                    pl, vl = p.strip().lower(), v.strip().lower()

                    # Bevar display: none og dynamiske procentbredder på tomme bar-elementer til JS
                    if pl == "display" and vl == "none":
                        kept_inline.append("display: none")
                        continue
                    if pl == "width" and vl.endswith("%") and vl != "100%" and not vl.startswith("100%"):
                        kept_inline.append(f"width: {v.strip()}")
                        continue

                    nv = normalize_decl_colors(p, v, is_form_control=is_ctrl)
                    extracted_decls.append(f"{p.strip().lower()}: {nv}")

                if not extracted_decls:
                    return m.group(0)

                inline_attrs_extracted += 1
                decl_key = "; ".join(extracted_decls)
                if decl_key not in inline_rule_cache:
                    role = role_suffix_for_tag(tag_name)
                    role_counters[role] = role_counters.get(role, 0) + 1
                    gen_cls = f"if-{pfx}-{role}-{role_counters[role]}"
                    inline_rule_cache[decl_key] = gen_cls
                    file_css_rules.append(f":root .{gen_cls} {{ {decl_key}; }}")
                else:
                    gen_cls = inline_rule_cache[decl_key]

                new_style_attr = f' style="{"; ".join(kept_inline)};"' if kept_inline else ""
                updated_attrs = attrs[: st_m.start()] + new_style_attr + attrs[st_m.end() :]
                updated_attrs = add_class_to_attrs(updated_attrs, gen_cls)
                return f"<{tag_name}{updated_attrs}{close_slash}>"

            new_chunks.append(OPEN_TAG_RE.sub(repl_html_tag, chunk))

        updated_text = "".join(new_chunks).lstrip("\n")
        if updated_text != orig:
            path.write_text(updated_text, encoding="utf-8")
            files_updated += 1

        if file_css_rules:
            extracted_scss_sections.append(
                f"// --- {fname} ---\n" + "\n".join(file_css_rules)
            )

    full_scss = BASE_WIDGETS_SCSS.rstrip() + "\n\n" + "\n\n".join(extracted_scss_sections) + "\n"
    SASS_OUT.parent.mkdir(parents=True, exist_ok=True)
    SASS_OUT.write_text(full_scss, encoding="utf-8")

    # Opdatér assets/css/main.scss til @use uden deprecation-warnings
    if MAIN_SCSS.exists():
        mtxt = MAIN_SCSS.read_text(encoding="utf-8")
        mtxt = re.sub(r'@import\s+"minimal-craft"\s*;', '@use "minimal-craft";', mtxt)
        mtxt = re.sub(r'@import\s+"signup"\s*;', '@use "signup";', mtxt)
        if '@use "widgets";' not in mtxt:
            if '@use "signup";' in mtxt:
                mtxt = mtxt.replace('@use "signup";', '@use "signup";\n@use "widgets";', 1)
            elif '@use "minimal-craft";' in mtxt:
                mtxt = mtxt.replace('@use "minimal-craft";', '@use "minimal-craft";\n@use "widgets";', 1)
        MAIN_SCSS.write_text(mtxt, encoding="utf-8")

    opens, closes = full_scss.count("{"), full_scss.count("}")
    print(f"Færdig! Opdaterede {files_updated} include-filer.")
    print(f"Fjernede {style_tags_removed} <style>-blokke og flyttede {inline_attrs_extracted} inline style-attributter.")
    print(f"Skrev {SASS_OUT.relative_to(ROOT)} ({len(full_scss):,} bytes, tuborgklammer i balance: {opens == closes} [{opens}/{closes}]).")


if __name__ == "__main__":
    process_includes()