# -*- coding: utf-8 -*-
"""Generates 6 individual HyperFrames HTML flowchart compositions
matching every function in burs_takip.c (ISO 5807 symbols + GSAP timelines)."""

import html
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
COMP_DIR = os.path.join(ROOT, "compositions")
os.makedirs(COMP_DIR, exist_ok=True)
os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)

W, H = 1080, 1920

# Color palette — high-contrast dark slate developer theme
PALETTE = {
    "bg": "#0b1120",
    "grid": "#1e293b",
    "header_bg": "#0f172a",
    "accent": "#38bdf8",
    "text": "#f1f5f9",
    "muted": "#94a3b8",
    "line": "#64748b",
    "yes": "#22c55e",
    "no": "#f43f5e",
    "loop": "#60a5fa",
    "start_fill": "#064e3b",
    "start_stroke": "#10b981",
    "end_fill": "#7f1d1d",
    "end_stroke": "#f43f5e",
    "ok_end_fill": "#14532d",
    "ok_end_stroke": "#22c55e",
    "proc_fill": "#172554",
    "proc_stroke": "#3b82f6",
    "sub_fill": "#134e4a",
    "sub_stroke": "#14b8a6",
    "io_fill": "#422006",
    "io_stroke": "#f59e0b",
    "dec_fill": "#3b0764",
    "dec_stroke": "#a855f7",
    "err_fill": "#450a0a",
    "err_stroke": "#ef4444",
    "note_fill": "#0f172a",
    "note_stroke": "#334155",
}


def esc(s):
    return html.escape(s)


def text_block(cx, cy, lines, font_size=19, fill=None, bold=False, mono=False, line_h=24):
    fill = fill or PALETTE["text"]
    ff = "'Cascadia Code', 'Consolas', 'Courier New', monospace" if mono else "'Segoe UI', 'Inter', Arial, sans-serif"
    fw = "700" if bold else "500"
    total_h = (len(lines) - 1) * line_h
    start_y = cy - total_h / 2
    parts = []
    for i, ln in enumerate(lines):
        y = start_y + i * line_h
        parts.append(
            f'<text x="{cx:.1f}" y="{y:.1f}" fill="{fill}" font-family="{ff}" '
            f'font-size="{font_size}" font-weight="{fw}" text-anchor="middle" '
            f'dominant-baseline="central">{esc(ln)}</text>'
        )
    return "\n".join(parts)


class Diagram:
    def __init__(self, comp_id, badge, title, signature, line_info, subtitle):
        self.comp_id = comp_id
        self.badge = badge
        self.title = title
        self.signature = signature
        self.line_info = line_info
        self.subtitle = subtitle
        self.nodes = []   # (id, svg_str, step_order)
        self.edges = []   # (id, svg_str, step_order)
        self.badges = []  # (id, svg_str, step_order)
        self.extras = []
        self._idx = 0

    def _next_id(self, prefix):
        self._idx += 1
        return f"{prefix}_{self._idx}"

    def oval(self, cx, cy, w, h, lines, kind="start", font_size=19, order=None):
        if kind == "start":
            fill, stroke = PALETTE["start_fill"], PALETTE["start_stroke"]
        elif kind == "ok":
            fill, stroke = PALETTE["ok_end_fill"], PALETTE["ok_end_stroke"]
        else:
            fill, stroke = PALETTE["end_fill"], PALETTE["end_stroke"]
        nid = self._next_id("node")
        r = h / 2
        svg = (
            f'<g id="{nid}" class="hf-node">'
            f'<rect x="{cx - w/2:.1f}" y="{cy - h/2:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{r:.1f}" ry="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="3.2" filter="url(#shadow)"/>'
            f'{text_block(cx, cy, lines, font_size=font_size, bold=True, line_h=font_size+6)}'
            f'</g>'
        )
        self.nodes.append((nid, svg, order))

    def rect(self, cx, cy, w, h, lines, kind="proc", font_size=17, mono_lines=None, order=None):
        if kind == "err":
            fill, stroke, tcol = PALETTE["err_fill"], PALETTE["err_stroke"], "#fecaca"
        elif kind == "note":
            fill, stroke, tcol = PALETTE["note_fill"], PALETTE["note_stroke"], "#cbd5e1"
        else:
            fill, stroke, tcol = PALETTE["proc_fill"], PALETTE["proc_stroke"], PALETTE["text"]
        nid = self._next_id("node")
        line_h = font_size + 7
        total_h = (len(lines) - 1) * line_h
        sy = cy - total_h / 2
        tparts = []
        for i, ln in enumerate(lines):
            is_mono = (mono_lines is True) or (isinstance(mono_lines, set) and i in mono_lines)
            ff = "'Cascadia Code', 'Consolas', monospace" if is_mono else "'Segoe UI', Arial, sans-serif"
            fw = "600" if (i == 0 and kind != "note" and not is_mono) else "500"
            tparts.append(
                f'<text x="{cx:.1f}" y="{sy + i*line_h:.1f}" fill="{tcol}" font-family="{ff}" '
                f'font-size="{font_size}" font-weight="{fw}" text-anchor="middle" dominant-baseline="central">{esc(ln)}</text>'
            )
        svg = (
            f'<g id="{nid}" class="hf-node">'
            f'<rect x="{cx - w/2:.1f}" y="{cy - h/2:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="10" ry="10" fill="{fill}" stroke="{stroke}" stroke-width="2.8" filter="url(#shadow)"/>'
            + "\n".join(tparts)
            + f'</g>'
        )
        self.nodes.append((nid, svg, order))

    def subroutine(self, cx, cy, w, h, lines, font_size=16.5, mono_lines=None, order=None):
        """ISO 5807 predefined process (double vertical bars)."""
        fill, stroke = PALETTE["sub_fill"], PALETTE["sub_stroke"]
        nid = self._next_id("node")
        x0, y0 = cx - w / 2, cy - h / 2
        bar = 14
        line_h = font_size + 7
        total_h = (len(lines) - 1) * line_h
        sy = cy - total_h / 2
        tparts = []
        for i, ln in enumerate(lines):
            is_mono = (mono_lines is True) or (isinstance(mono_lines, set) and i in mono_lines)
            ff = "'Cascadia Code', 'Consolas', monospace" if is_mono else "'Segoe UI', Arial, sans-serif"
            fw = "600" if i == 0 else "500"
            tparts.append(
                f'<text x="{cx:.1f}" y="{sy + i*line_h:.1f}" fill="#ccfbf1" font-family="{ff}" '
                f'font-size="{font_size}" font-weight="{fw}" text-anchor="middle" dominant-baseline="central">{esc(ln)}</text>'
            )
        svg = (
            f'<g id="{nid}" class="hf-node">'
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="8" ry="8" fill="{fill}" stroke="{stroke}" stroke-width="2.8" filter="url(#shadow)"/>'
            f'<line x1="{x0 + bar:.1f}" y1="{y0:.1f}" x2="{x0 + bar:.1f}" y2="{y0 + h:.1f}" stroke="{stroke}" stroke-width="2.4"/>'
            f'<line x1="{x0 + w - bar:.1f}" y1="{y0:.1f}" x2="{x0 + w - bar:.1f}" y2="{y0 + h:.1f}" stroke="{stroke}" stroke-width="2.4"/>'
            + "\n".join(tparts)
            + f'</g>'
        )
        self.nodes.append((nid, svg, order))

    def io(self, cx, cy, w, h, lines, font_size=17, mono_lines=None, order=None):
        fill, stroke = PALETTE["io_fill"], PALETTE["io_stroke"]
        nid = self._next_id("node")
        skew = 22
        pts = (
            f"{cx - w/2 + skew:.1f},{cy - h/2:.1f} "
            f"{cx + w/2 + skew:.1f},{cy - h/2:.1f} "
            f"{cx + w/2 - skew:.1f},{cy + h/2:.1f} "
            f"{cx - w/2 - skew:.1f},{cy + h/2:.1f}"
        )
        line_h = font_size + 7
        total_h = (len(lines) - 1) * line_h
        sy = cy - total_h / 2
        tparts = []
        for i, ln in enumerate(lines):
            is_mono = (mono_lines is True) or (isinstance(mono_lines, set) and i in mono_lines)
            ff = "'Cascadia Code', 'Consolas', monospace" if is_mono else "'Segoe UI', Arial, sans-serif"
            tparts.append(
                f'<text x="{cx:.1f}" y="{sy + i*line_h:.1f}" fill="#fef3c7" font-family="{ff}" '
                f'font-size="{font_size}" font-weight="600" text-anchor="middle" dominant-baseline="central">{esc(ln)}</text>'
            )
        svg = (
            f'<g id="{nid}" class="hf-node">'
            f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="2.8" stroke-linejoin="round" filter="url(#shadow)"/>'
            + "\n".join(tparts)
            + f'</g>'
        )
        self.nodes.append((nid, svg, order))

    def diamond(self, cx, cy, w, h, lines, font_size=16.5, mono_lines=None, order=None):
        fill, stroke = PALETTE["dec_fill"], PALETTE["dec_stroke"]
        nid = self._next_id("node")
        pts = f"{cx:.1f},{cy - h/2:.1f} {cx + w/2:.1f},{cy:.1f} {cx:.1f},{cy + h/2:.1f} {cx - w/2:.1f},{cy:.1f}"
        line_h = font_size + 6
        total_h = (len(lines) - 1) * line_h
        sy = cy - total_h / 2
        tparts = []
        for i, ln in enumerate(lines):
            is_mono = (mono_lines is True) or (isinstance(mono_lines, set) and i in mono_lines)
            ff = "'Cascadia Code', 'Consolas', monospace" if is_mono else "'Segoe UI', Arial, sans-serif"
            tparts.append(
                f'<text x="{cx:.1f}" y="{sy + i*line_h:.1f}" fill="#f3e8ff" font-family="{ff}" '
                f'font-size="{font_size}" font-weight="600" text-anchor="middle" dominant-baseline="central">{esc(ln)}</text>'
            )
        svg = (
            f'<g id="{nid}" class="hf-node">'
            f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="2.8" stroke-linejoin="round" filter="url(#shadow)"/>'
            + "\n".join(tparts)
            + f'</g>'
        )
        self.nodes.append((nid, svg, order))

    def arrow(self, points, color=None, marker="arrow-slate", dashed=False, label=None, label_pos=None, label_color=None, order=None):
        color = color or PALETTE["line"]
        eid = self._next_id("edge")
        d = f"M {points[0][0]:.1f} {points[0][1]:.1f}"
        for px, py in points[1:]:
            d += f" L {px:.1f} {py:.1f}"
        dash_attr = ' stroke-dasharray="9 6"' if dashed else ""
        svg = (
            f'<path id="{eid}" class="hf-edge" d="{d}" fill="none" stroke="{color}" '
            f'stroke-width="3" stroke-linecap="round" stroke-linejoin="round" '
            f'marker-end="url(#{marker})"{dash_attr}/>'
        )
        self.edges.append((eid, svg, order))
        if label:
            lx, ly = label_pos if label_pos else (
                (points[0][0] + points[1][0]) / 2,
                (points[0][1] + points[1][1]) / 2,
            )
            lc = label_color or color
            bid = self._next_id("badge")
            bw = max(56, len(label) * 9.8 + 18)
            bh = 27
            bsvg = (
                f'<g id="{bid}" class="hf-badge">'
                f'<rect x="{lx - bw/2:.1f}" y="{ly - bh/2:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
                f'rx="7" ry="7" fill="#0f172a" stroke="{lc}" stroke-width="2"/>'
                f'<text x="{lx:.1f}" y="{ly:.1f}" fill="{lc}" font-family="\'Segoe UI\', Arial, sans-serif" '
                f'font-size="14.5" font-weight="700" text-anchor="middle" dominant-baseline="central">{esc(label)}</text>'
                f'</g>'
            )
            self.badges.append((bid, bsvg, order))

    def render_html(self, duration=5.0):
        header_svg = f"""
        <rect x="0" y="0" width="{W}" height="146" fill="{PALETTE['header_bg']}"/>
        <line x1="0" y1="146" x2="{W}" y2="146" stroke="{PALETTE['accent']}" stroke-width="3"/>
        <rect x="40" y="24" width="118" height="32" rx="16" fill="#0c4a6e" stroke="{PALETTE['accent']}" stroke-width="1.8"/>
        <text x="99" y="40" fill="#e0f2fe" font-family="'Cascadia Code', Consolas, monospace" font-size="14.5" font-weight="700" text-anchor="middle" dominant-baseline="central">{esc(self.badge)}</text>
        <text x="176" y="40" fill="{PALETTE['muted']}" font-family="'Cascadia Code', Consolas, monospace" font-size="14.5" dominant-baseline="central">{esc(self.line_info)}</text>
        <text x="40" y="84" fill="{PALETTE['text']}" font-family="'Segoe UI', Arial, sans-serif" font-size="33" font-weight="800" dominant-baseline="central">{esc(self.title)}</text>
        <text x="40" y="120" fill="#7dd3fc" font-family="'Cascadia Code', Consolas, monospace" font-size="15.5" font-weight="600" dominant-baseline="central">{esc(self.signature)}</text>
        """

        legend_svg = f"""
        <rect x="36" y="1802" width="1008" height="90" rx="14" fill="{PALETTE['header_bg']}" stroke="#334155" stroke-width="2"/>
        <text x="64" y="1828" fill="{PALETTE['muted']}" font-family="'Segoe UI', Arial, sans-serif" font-size="13" font-weight="700" letter-spacing="1.2">ISO 5807 SEMBOL AÇIKLAMASI  •  {esc(self.subtitle)}</text>

        <rect x="64" y="1844" width="44" height="24" rx="12" fill="{PALETTE['start_fill']}" stroke="{PALETTE['start_stroke']}" stroke-width="2.2"/>
        <text x="118" y="1856" fill="{PALETTE['text']}" font-family="'Segoe UI', Arial, sans-serif" font-size="15" dominant-baseline="central">Başla / Dönüş</text>

        <rect x="252" y="1844" width="44" height="24" rx="5" fill="{PALETTE['proc_fill']}" stroke="{PALETTE['proc_stroke']}" stroke-width="2.2"/>
        <text x="306" y="1856" fill="{PALETTE['text']}" font-family="'Segoe UI', Arial, sans-serif" font-size="15" dominant-baseline="central">İşlem</text>

        <rect x="380" y="1844" width="48" height="24" rx="4" fill="{PALETTE['sub_fill']}" stroke="{PALETTE['sub_stroke']}" stroke-width="2.2"/>
        <line x1="388" y1="1844" x2="388" y2="1868" stroke="{PALETTE['sub_stroke']}" stroke-width="1.8"/>
        <line x1="420" y1="1844" x2="420" y2="1868" stroke="{PALETTE['sub_stroke']}" stroke-width="1.8"/>
        <text x="438" y="1856" fill="{PALETTE['text']}" font-family="'Segoe UI', Arial, sans-serif" font-size="15" dominant-baseline="central">Fonksiyon Çağrısı</text>

        <polygon points="610,1844 654,1844 644,1868 600,1868" fill="{PALETTE['io_fill']}" stroke="{PALETTE['io_stroke']}" stroke-width="2.2"/>
        <text x="664" y="1856" fill="{PALETTE['text']}" font-family="'Segoe UI', Arial, sans-serif" font-size="15" dominant-baseline="central">Dosya / Ekran G/Ç</text>

        <polygon points="846,1842 868,1856 846,1870 824,1856" fill="{PALETTE['dec_fill']}" stroke="{PALETTE['dec_stroke']}" stroke-width="2.2"/>
        <text x="878" y="1856" fill="{PALETTE['text']}" font-family="'Segoe UI', Arial, sans-serif" font-size="15" dominant-baseline="central">Karar / Döngü</text>
        """

        defs = f"""
        <defs>
          <pattern id="dotgrid" width="32" height="32" patternUnits="userSpaceOnUse">
            <circle cx="1.5" cy="1.5" r="1.2" fill="{PALETTE['grid']}"/>
          </pattern>
          <filter id="shadow" x="-10%" y="-10%" width="120%" height="130%">
            <feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="#020617" flood-opacity="0.55"/>
          </filter>
          <marker id="arrow-slate" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
            <path d="M 0 1 L 11 6 L 0 11 z" fill="{PALETTE['line']}"/>
          </marker>
          <marker id="arrow-green" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
            <path d="M 0 1 L 11 6 L 0 11 z" fill="{PALETTE['yes']}"/>
          </marker>
          <marker id="arrow-red" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
            <path d="M 0 1 L 11 6 L 0 11 z" fill="{PALETTE['no']}"/>
          </marker>
          <marker id="arrow-blue" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
            <path d="M 0 1 L 11 6 L 0 11 z" fill="{PALETTE['loop']}"/>
          </marker>
        </defs>
        """

        edges_svg = "\n".join(s for _, s, _ in self.edges)
        nodes_svg = "\n".join(s for _, s, _ in self.nodes)
        badges_svg = "\n".join(s for _, s, _ in self.badges)
        extras_svg = "\n".join(self.extras)

        total_items = len(self.nodes)
        step = min(0.22, 2.6 / max(total_items, 1))

        # Animation script: reveal nodes sequentially, fade edges and badges shortly after
        anim_lines = [
            f'tl.fromTo("#header-group", {{ opacity: 0, y: -12 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }}, 0);',
            f'tl.fromTo("#legend-group", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }}, 0.15);',
        ]
        for i, (nid, _, ord_val) in enumerate(self.nodes):
            t = 0.25 + (ord_val if ord_val is not None else i) * step
            anim_lines.append(
                f'tl.fromTo("#{nid}", {{ opacity: 0, scale: 0.94, transformOrigin: "center center" }}, '
                f'{{ opacity: 1, scale: 1, duration: 0.28, ease: "power2.out" }}, {t:.2f});'
            )
        for i, (eid, _, ord_val) in enumerate(self.edges):
            t = 0.32 + (ord_val if ord_val is not None else min(i, total_items - 1)) * step
            anim_lines.append(
                f'tl.fromTo("#{eid}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.26, ease: "power1.out" }}, {t:.2f});'
            )
        for i, (bid, _, ord_val) in enumerate(self.badges):
            t = 0.40 + (ord_val if ord_val is not None else min(i, total_items - 1)) * step
            anim_lines.append(
                f'tl.fromTo("#{bid}", {{ opacity: 0, scale: 0.88, transformOrigin: "center center" }}, '
                f'{{ opacity: 1, scale: 1, duration: 0.22, ease: "power2.out" }}, {t:.2f});'
            )

        anim_js = "\n      ".join(anim_lines)

        return f"""<!doctype html>
<html lang="tr">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>{esc(self.title)} - HyperFrames Akış Şeması</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{
        width: {W}px;
        height: {H}px;
        overflow: hidden;
        background: {PALETTE['bg']};
      }}
      #root {{
        position: relative;
        width: {W}px;
        height: {H}px;
        background: {PALETTE['bg']};
      }}
      .clip {{
        position: absolute;
        inset: 0;
        width: {W}px;
        height: {H}px;
      }}
      svg {{
        display: block;
        width: {W}px;
        height: {H}px;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="{esc(self.comp_id)}"
      data-start="0"
      data-duration="{duration}"
      data-width="{W}"
      data-height="{H}"
    >
      <div id="{esc(self.comp_id)}-stage" class="clip" data-start="0" data-duration="{duration}" data-track-index="0">
        <svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
          {defs}
          <rect x="0" y="0" width="{W}" height="{H}" fill="{PALETTE['bg']}"/>
          <rect x="0" y="146" width="{W}" height="{H - 146}" fill="url(#dotgrid)"/>
          <g id="header-group">{header_svg}</g>
          <g id="extras-group">{extras_svg}</g>
          <g id="edges-group">{edges_svg}</g>
          <g id="nodes-group">{nodes_svg}</g>
          <g id="badges-group">{badges_svg}</g>
          <g id="legend-group">{legend_svg}</g>
        </svg>
      </div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {anim_js}
      window.__timelines["{esc(self.comp_id)}"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""


def build_01():
    d = Diagram(
        comp_id="fn-dosyadanOgrenciOku",
        badge="FONKSİYON 1/6",
        title="dosyadanOgrenciOku()",
        signature="Ogrenci *dosyadanOgrenciOku(const char *dosyaAdi, int *kayitSayisi)",
        line_info="burs_takip.c  •  Satır 58–105",
        subtitle="Dinamik dizi + realloc ile dosyadan öğrenci okuma",
    )
    cx = 405
    ex = 835

    d.oval(cx, 205, 250, 58, ["BAŞLA"], kind="start", font_size=20)
    d.io(cx, 305, 380, 62, ['fp = fopen(dosyaAdi, "r")'], mono_lines=True, font_size=16)
    d.diamond(cx, 425, 290, 112, ["fp == NULL ?"], mono_lines=True, font_size=17)

    # Error 1
    d.rect(ex, 425, 286, 84, ["Hata mesajı yazdır", "*kayitSayisi = 0"], kind="err", mono_lines={1}, font_size=15.5)
    d.oval(ex, 535, 210, 50, ["return NULL"], kind="end", font_size=16)

    d.rect(cx, 575, 445, 92, [
        "kapasite = 16;  adet = 0;",
        "liste = malloc(kapasite * sizeof(Ogrenci))",
    ], mono_lines=True, font_size=15.5)
    d.diamond(cx, 720, 300, 114, ["liste == NULL ?"], mono_lines=True, font_size=17)

    # Error 2
    d.rect(ex, 720, 286, 94, ["Hata mesajı yazdır", "fclose(fp);", "*kayitSayisi = 0"], kind="err", mono_lines={1, 2}, font_size=15)
    d.oval(ex, 835, 210, 50, ["return NULL"], kind="end", font_size=16)

    d.diamond(cx, 910, 410, 132, ["fscanf(fp, \"%11s %lf\",", "gecici.tc, &gecici.miktar)", "== 2 ?"], mono_lines=True, font_size=14.2)

    d.diamond(cx, 1065, 290, 108, ["adet >= kapasite ?"], mono_lines=True, font_size=16)
    d.rect(cx, 1190, 430, 82, [
        "kapasite *= 2;",
        "yeniListe = realloc(liste, kapasite * ...)",
    ], mono_lines=True, font_size=14.8)
    d.diamond(cx, 1320, 320, 112, ["yeniListe == NULL ?"], mono_lines=True, font_size=16)

    # Error 3
    d.rect(ex, 1320, 286, 104, ["Hata mesajı yazdır", "free(liste); fclose(fp);", "*kayitSayisi = 0"], kind="err", mono_lines={1, 2}, font_size=15)
    d.oval(ex, 1440, 210, 50, ["return NULL"], kind="end", font_size=16)

    d.rect(cx, 1435, 310, 58, ["liste = yeniListe;"], mono_lines=True, font_size=16)
    d.rect(cx, 1530, 390, 68, [
        "*(liste + adet) = gecici;",
        "adet++;",
    ], mono_lines=True, font_size=15.5)
    d.rect(cx, 1630, 360, 62, ["fclose(fp);", "*kayitSayisi = adet;"], mono_lines=True, font_size=15.5)
    d.oval(cx, 1730, 260, 56, ["return liste"], kind="ok", font_size=19)

    # Edges
    d.arrow([(cx, 234), (cx, 274)])
    d.arrow([(cx, 336), (cx, 369)])
    d.arrow([(cx + 145, 425), (ex - 143, 425)], color=PALETTE["no"], marker="arrow-red", label="Evet", label_pos=(620, 425))
    d.arrow([(ex, 467), (ex, 510)], color=PALETTE["no"], marker="arrow-red")
    d.arrow([(cx, 481), (cx, 529)], color=PALETTE["yes"], marker="arrow-green", label="Hayır", label_pos=(cx, 505))
    d.arrow([(cx, 621), (cx, 663)])
    d.arrow([(cx + 150, 720), (ex - 143, 720)], color=PALETTE["no"], marker="arrow-red", label="Evet", label_pos=(622, 720))
    d.arrow([(ex, 767), (ex, 810)], color=PALETTE["no"], marker="arrow-red")
    d.arrow([(cx, 777), (cx, 844)], color=PALETTE["yes"], marker="arrow-green", label="Hayır", label_pos=(cx, 810))

    # fscanf Hayır (EOF) -> outer right rail x=1025 down to fclose
    d.arrow([(cx + 205, 910), (1025, 910), (1025, 1630), (cx + 180, 1630)], color=PALETTE["muted"], marker="arrow-slate", label="Hayır (EOF)", label_pos=(800, 910), label_color=PALETTE["text"])

    d.arrow([(cx, 976), (cx, 1011)], color=PALETTE["yes"], marker="arrow-green", label="Evet", label_pos=(cx, 993))
    d.arrow([(cx, 1119), (cx, 1149)], color=PALETTE["yes"], marker="arrow-green", label="Evet", label_pos=(cx, 1134))
    # adet >= kapasite Hayır -> left bypass into *(liste + adet)
    d.arrow([(cx - 145, 1065), (145, 1065), (145, 1515), (cx - 195, 1515)], color=PALETTE["loop"], marker="arrow-blue", label="Hayır", label_pos=(195, 1065))

    d.arrow([(cx, 1231), (cx, 1264)])
    d.arrow([(cx + 160, 1320), (ex - 143, 1320)], color=PALETTE["no"], marker="arrow-red", label="Evet", label_pos=(628, 1320))
    d.arrow([(ex, 1372), (ex, 1415)], color=PALETTE["no"], marker="arrow-red")
    d.arrow([(cx, 1376), (cx, 1406)], color=PALETTE["yes"], marker="arrow-green", label="Hayır", label_pos=(cx, 1391))
    d.arrow([(cx, 1464), (cx, 1496)])

    # Loop back from *(liste + adet) to fscanf
    d.arrow([(cx - 195, 1546), (72, 1546), (72, 910), (cx - 205, 910)], color=PALETTE["loop"], marker="arrow-blue", dashed=True, label="Sonraki satır", label_pos=(72, 1225), label_color=PALETTE["loop"])
    d.arrow([(cx, 1564), (cx, 1599)])  # Wait: after loop completes via EOF rail; avoid misleading fall-through arrow!
    # Remove the fall-through edge we just added — loop back is the ONLY exit from *(liste + adet)!
    d.edges.pop()

    d.arrow([(cx, 1661), (cx, 1702)])
    return d


def build_02():
    d = Diagram(
        comp_id="fn-odemeYapildiMi",
        badge="FONKSİYON 2/6",
        title="odemeYapildiMi()",
        signature="int odemeYapildiMi(const char *arananTC, const Ogrenci *verilenListesi, int verilenSayisi)",
        line_info="burs_takip.c  •  Satır 119–127",
        subtitle="Pointer aritmetiği ve strcmp ile TC arama",
    )
    cx = 430
    ex = 850

    d.oval(cx, 270, 290, 68, ["BAŞLA", "Parametreleri al"], kind="start", font_size=18)
    d.rect(cx, 440, 440, 84, [
        "Pointer başlat:",
        "const Ogrenci *ptr = verilenListesi;",
    ], mono_lines={1}, font_size=16.5)

    d.diamond(cx, 650, 420, 152, [
        "ptr < verilenListesi",
        "+ verilenSayisi ?",
    ], mono_lines=True, font_size=17)
    d.oval(ex, 650, 260, 74, ["return 0", "(Ödeme Yapılmadı)"], kind="end", font_size=16.5)

    d.diamond(cx, 930, 410, 154, [
        "strcmp(ptr->tc,",
        "arananTC) == 0 ?",
    ], mono_lines=True, font_size=17)
    d.oval(ex, 930, 260, 74, ["return 1", "(Ödeme Yapıldı)"], kind="ok", font_size=16.5)

    d.rect(cx, 1185, 340, 76, [
        "Sonraki kayda geç:",
        "ptr++;",
    ], mono_lines={1}, font_size=17)

    # Informative code/pointer summary box at bottom
    d.rect(540, 1535, 920, 230, [
        "POINTER VE DİZİ DÖNGÜ ÖZETİ",
        "for (const Ogrenci *ptr = verilenListesi; ptr < verilenListesi + verilenSayisi; ptr++)",
        "•  ptr, her adımda sizeof(Ogrenci) bayt ilerleyerek sonraki öğrenciyi gösterir.",
        "•  ptr->tc ifadesi (*ptr).tc ile aynıdır ve öğrencinin TC kimlik numarasını okur.",
        "•  İlk eşleşmede erken çıkış yapılır (return 1); liste biterse 0 döner.",
    ], kind="note", mono_lines={1}, font_size=16)

    # Edges
    d.arrow([(cx, 304), (cx, 398)])
    d.arrow([(cx, 482), (cx, 574)])
    d.arrow([(cx + 210, 650), (ex - 130, 650)], color=PALETTE["no"], marker="arrow-red", label="Hayır", label_pos=(678, 650))
    d.arrow([(cx, 726), (cx, 853)], color=PALETTE["yes"], marker="arrow-green", label="Evet", label_pos=(cx, 788))
    d.arrow([(cx + 205, 930), (ex - 130, 930)], color=PALETTE["yes"], marker="arrow-green", label="Evet", label_pos=(676, 930))
    d.arrow([(cx, 1007), (cx, 1147)], color=PALETTE["no"], marker="arrow-red", label="Hayır", label_pos=(cx, 1076))
    # Loop back
    d.arrow([(cx - 170, 1185), (112, 1185), (112, 650), (cx - 210, 650)], color=PALETTE["loop"], marker="arrow-blue", dashed=True, label="Döngü", label_pos=(112, 920), label_color=PALETTE["loop"])
    return d


def build_03():
    d = Diagram(
        comp_id="fn-almayanlariBul",
        badge="FONKSİYON 3/6",
        title="almayanlariBul()",
        signature="Ogrenci *almayanlariBul(bursListesi, bursSayisi, verilenListesi, verilenSayisi, *almayanSayisi, *toplam)",
        line_info="burs_takip.c  •  Satır 143–173",
        subtitle="Bursunu almayan öğrencileri dinamik dizide toplama",
    )
    cx = 415
    ex = 845

    d.oval(cx, 210, 260, 58, ["BAŞLA"], kind="start", font_size=20)
    d.rect(cx, 325, 480, 92, [
        "ayir = (bursSayisi > 0) ? bursSayisi : 1;",
        "almayanListesi = malloc(ayir * sizeof(Ogrenci));",
    ], mono_lines=True, font_size=14.8)

    d.diamond(cx, 480, 340, 120, ["almayanListesi", "== NULL ?"], mono_lines=True, font_size=16.5)
    d.rect(ex, 480, 290, 104, [
        "Hata mesajı yazdır",
        "*almayanSayisi = 0;",
        "*toplamAlinmayan = 0.0;",
    ], kind="err", mono_lines={1, 2}, font_size=15)
    d.oval(ex, 600, 210, 52, ["return NULL"], kind="end", font_size=16)

    d.rect(cx, 645, 440, 84, [
        "sayac = 0;  toplam = 0.0;",
        "const Ogrenci *p = bursListesi;",
    ], mono_lines=True, font_size=15.5)

    d.diamond(cx, 805, 360, 126, [
        "p < bursListesi",
        "+ bursSayisi ?",
    ], mono_lines=True, font_size=16.5)

    d.subroutine(cx, 995, 470, 84, [
        "Alt Program Çağrısı:",
        "odemeYapildiMi(p->tc, verilenListesi, ...)",
    ], mono_lines={1}, font_size=15)

    d.diamond(cx, 1155, 310, 118, ["Dönüş == 0 ?", "(Ödeme yok mu?)"], mono_lines={0}, font_size=15.5)

    d.rect(cx, 1325, 430, 96, [
        "*(almayanListesi + sayac) = *p;",
        "toplam += p->miktar;",
        "sayac++;",
    ], mono_lines=True, font_size=15.5)

    d.rect(cx, 1455, 300, 58, ["p++;  (Sonraki öğrenci)"], mono_lines=False, font_size=16)

    d.rect(cx, 1580, 440, 82, [
        "*almayanSayisi = sayac;",
        "*toplamAlinmayan = toplam;",
    ], mono_lines=True, font_size=16)
    d.oval(cx, 1710, 320, 58, ["return almayanListesi"], kind="ok", font_size=18)

    # Edges
    d.arrow([(cx, 239), (cx, 279)])
    d.arrow([(cx, 371), (cx, 420)])
    d.arrow([(cx + 170, 480), (ex - 145, 480)], color=PALETTE["no"], marker="arrow-red", label="Evet", label_pos=(642, 480))
    d.arrow([(ex, 532), (ex, 574)], color=PALETTE["no"], marker="arrow-red")
    d.arrow([(cx, 540), (cx, 603)], color=PALETTE["yes"], marker="arrow-green", label="Hayır", label_pos=(cx, 572))
    d.arrow([(cx, 687), (cx, 742)])

    # Loop Hayır -> outer right rail down to *almayanSayisi
    d.arrow([(cx + 180, 805), (990, 805), (990, 1580), (cx + 220, 1580)], color=PALETTE["muted"], marker="arrow-slate", label="Hayır (Bitti)", label_pos=(790, 805), label_color=PALETTE["text"])

    d.arrow([(cx, 868), (cx, 953)], color=PALETTE["yes"], marker="arrow-green", label="Evet", label_pos=(cx, 910))
    d.arrow([(cx, 1037), (cx, 1096)])
    d.arrow([(cx, 1214), (cx, 1277)], color=PALETTE["yes"], marker="arrow-green", label="Evet", label_pos=(cx, 1245))
    # Sonuc != 0 (ödenmiş) -> skip to p++
    d.arrow([(cx + 155, 1155), (765, 1155), (765, 1455), (cx + 150, 1455)], color=PALETTE["no"], marker="arrow-red", label="Hayır (Ödendi)", label_pos=(680, 1155))
    d.arrow([(cx, 1373), (cx, 1426)])

    # Loop back from p++ to loop diamond
    d.arrow([(cx - 150, 1455), (84, 1455), (84, 805), (cx - 180, 805)], color=PALETTE["loop"], marker="arrow-blue", dashed=True, label="Döngü", label_pos=(84, 1130), label_color=PALETTE["loop"])
    d.arrow([(cx, 1621), (cx, 1681)])
    return d


def build_04():
    d = Diagram(
        comp_id="fn-almayanlariDosyayaYaz",
        badge="FONKSİYON 4/6",
        title="almayanlariDosyayaYaz()",
        signature="int almayanlariDosyayaYaz(const char *dosyaAdi, const Ogrenci *almayanListesi, int almayanSayisi, double toplam)",
        line_info="burs_takip.c  •  Satır 188–206",
        subtitle="Sonuçları ve toplam tutarı almayan.txt dosyasına yazma",
    )
    cx = 430
    ex = 850

    d.oval(cx, 225, 260, 62, ["BAŞLA"], kind="start", font_size=20)
    d.io(cx, 360, 410, 74, ['FILE *fp = fopen(dosyaAdi, "w");'], mono_lines=True, font_size=16)

    d.diamond(cx, 520, 310, 128, ["fp == NULL ?"], mono_lines=True, font_size=17.5)
    d.rect(ex, 520, 290, 84, ['fprintf(stderr, "Hata: ...");', "Dosya oluşturulamadı"], kind="err", mono_lines={0}, font_size=14.5)
    d.oval(ex, 650, 220, 56, ["return 0 (Hata)"], kind="end", font_size=16)

    d.rect(cx, 695, 360, 68, ["const Ogrenci *p = almayanListesi;"], mono_lines=True, font_size=16)

    d.diamond(cx, 865, 390, 140, [
        "p < almayanListesi",
        "+ almayanSayisi ?",
    ], mono_lines=True, font_size=16.5)

    d.io(cx, 1065, 450, 78, ['fprintf(fp, "%s %.2f\\n",', "p->tc, p->miktar);"], mono_lines=True, font_size=16)
    d.rect(cx, 1210, 310, 64, ["p++;  (Sonraki kayıt)"], font_size=16.5)

    d.io(cx, 1365, 480, 82, ['fprintf(fp, "Toplam    : %.2f TL\\n",', "toplamAlinmayan);"], mono_lines=True, font_size=15.5)
    d.rect(cx, 1505, 320, 64, ["fclose(fp);  (Dosyayı kapat)"], font_size=16.5)
    d.oval(cx, 1650, 280, 64, ["return 1 (Başarılı)"], kind="ok", font_size=18)

    # Edges
    d.arrow([(cx, 256), (cx, 323)])
    d.arrow([(cx, 397), (cx, 456)])
    d.arrow([(cx + 155, 520), (ex - 145, 520)], color=PALETTE["no"], marker="arrow-red", label="Evet", label_pos=(645, 520))
    d.arrow([(ex, 562), (ex, 622)], color=PALETTE["no"], marker="arrow-red")
    d.arrow([(cx, 584), (cx, 661)], color=PALETTE["yes"], marker="arrow-green", label="Hayır", label_pos=(cx, 622))
    d.arrow([(cx, 729), (cx, 795)])

    # Loop Hayır -> right rail down to Toplam fprintf
    d.arrow([(cx + 195, 865), (905, 865), (905, 1365), (cx + 240, 1365)], color=PALETTE["muted"], marker="arrow-slate", label="Hayır (Döngü bitti)", label_pos=(770, 865), label_color=PALETTE["text"])

    d.arrow([(cx, 935), (cx, 1026)], color=PALETTE["yes"], marker="arrow-green", label="Evet", label_pos=(cx, 980))
    d.arrow([(cx, 1104), (cx, 1178)])
    d.arrow([(cx - 155, 1210), (102, 1210), (102, 865), (cx - 195, 865)], color=PALETTE["loop"], marker="arrow-blue", dashed=True, label="Döngü", label_pos=(102, 1040), label_color=PALETTE["loop"])

    d.arrow([(cx, 1406), (cx, 1473)])
    d.arrow([(cx, 1537), (cx, 1618)])
    return d


def build_05():
    d = Diagram(
        comp_id="fn-konsolaOzetYazdir",
        badge="FONKSİYON 5/6",
        title="konsolaOzetYazdir()",
        signature="void konsolaOzetYazdir(bursSayisi, verilenSayisi, *almayanListesi, almayanSayisi, toplam)",
        line_info="burs_takip.c  •  Satır 212–238",
        subtitle="Program özetinin ve almayan listesinin konsola yazdırılması",
    )
    cx = 415
    ex = 855

    d.oval(cx, 215, 260, 58, ["BAŞLA"], kind="start", font_size=20)
    d.io(cx, 355, 490, 96, [
        'printf("BURS ODEME TAKIP PROGRAMI");',
        "bursSayisi, verilenSayisi,",
        "almayanSayisi ekrana yazdır",
    ], mono_lines={0}, font_size=15)
    d.io(cx, 500, 440, 68, ['printf("Bursunu Almayan Ogrenciler:\\n");'], mono_lines=True, font_size=15)

    d.diamond(cx, 665, 340, 134, ["almayanSayisi == 0 ?"], mono_lines=True, font_size=16.5)
    d.io(ex, 665, 300, 88, ['printf("Tum ogrencilere', 'burs odemesi yapilmistir.");'], mono_lines=True, font_size=14)

    d.rect(cx, 840, 360, 64, ["const Ogrenci *p = almayanListesi;"], mono_lines=True, font_size=15.5)
    d.diamond(cx, 995, 390, 132, [
        "p < almayanListesi",
        "+ almayanSayisi ?",
    ], mono_lines=True, font_size=16)

    d.io(cx, 1175, 440, 74, ['printf("  %s  %8.2f TL\\n",', "p->tc, p->miktar);"], mono_lines=True, font_size=15.5)
    d.rect(cx, 1305, 300, 60, ["p++;  (Sonraki kayıt)"], font_size=16)

    d.io(cx, 1495, 500, 94, [
        'printf("Toplam Alinmayan Burs : %.2f TL",', "toplamAlinmayan);",
        "almayan.txt kayıt mesajını yazdır",
    ], mono_lines={0, 1}, font_size=15)
    d.oval(cx, 1665, 290, 62, ["BİTİR (void dönüş)"], kind="ok", font_size=18.5)

    # Edges
    d.arrow([(cx, 244), (cx, 307)])
    d.arrow([(cx, 403), (cx, 466)])
    d.arrow([(cx, 534), (cx, 598)])
    d.arrow([(cx + 170, 665), (ex - 150, 665)], color=PALETTE["yes"], marker="arrow-green", label="Evet", label_pos=(645, 665))
    # Empty message -> down right side into summary footer
    d.arrow([(ex, 709), (ex, 1495), (cx + 250, 1495)], color=PALETTE["yes"], marker="arrow-green")

    d.arrow([(cx, 732), (cx, 808)], color=PALETTE["no"], marker="arrow-red", label="Hayır", label_pos=(cx, 770))
    d.arrow([(cx, 872), (cx, 929)])
    # Loop Hayır -> inner right rail x=730 down to summary footer
    d.arrow([(cx + 195, 995), (735, 995), (735, 1465), (cx + 250, 1465)], color=PALETTE["muted"], marker="arrow-slate", label="Hayır (Bitti)", label_pos=(678, 995), label_color=PALETTE["text"])

    d.arrow([(cx, 1061), (cx, 1138)], color=PALETTE["yes"], marker="arrow-green", label="Evet", label_pos=(cx, 1100))
    d.arrow([(cx, 1212), (cx, 1275)])
    d.arrow([(cx - 150, 1305), (96, 1305), (96, 995), (cx - 195, 995)], color=PALETTE["loop"], marker="arrow-blue", dashed=True, label="Döngü", label_pos=(96, 1150), label_color=PALETTE["loop"])
    d.arrow([(cx, 1542), (cx, 1634)])
    return d


def build_06():
    d = Diagram(
        comp_id="fn-main",
        badge="FONKSİYON 6/6",
        title="main()",
        signature="int main(void)",
        line_info="burs_takip.c  •  Satır 245–298",
        subtitle="Program akış koordinasyonu, hata temizliği ve bellek iadesi",
    )
    cx = 395
    ex = 845

    d.oval(cx, 200, 230, 52, ["BAŞLA"], kind="start", font_size=19)
    d.rect(cx, 295, 535, 76, [
        "#ifdef _WIN32: SetConsoleOutputCP(65001);",
        "bursSayisi=0; verilenSayisi=0; almayanSayisi=0; toplam=0.0;",
    ], mono_lines=True, font_size=13.2)

    d.subroutine(cx, 410, 490, 68, [
        'bursListesi = dosyadanOgrenciOku("burs.txt",', "&bursSayisi);"], mono_lines=True, font_size=14.2)
    d.diamond(cx, 530, 310, 96, ["bursListesi == NULL ?"], mono_lines=True, font_size=15)
    d.rect(ex, 530, 300, 64, ["Hata mesajı yazdır"], kind="err", font_size=15)
    d.oval(ex, 610, 175, 42, ["return 1"], kind="end", font_size=15)

    d.subroutine(cx, 665, 510, 68, [
        'verilenListesi = dosyadanOgrenciOku("verilen.txt",', "&verilenSayisi);"], mono_lines=True, font_size=13.8)
    d.diamond(cx, 785, 330, 96, ["verilenListesi == NULL ?"], mono_lines=True, font_size=14.8)
    d.rect(ex, 785, 300, 70, ["free(bursListesi);", "Hata mesajı yazdır"], kind="err", mono_lines={0}, font_size=14.5)
    d.oval(ex, 870, 175, 42, ["return 1"], kind="end", font_size=15)

    d.subroutine(cx, 920, 490, 68, [
        "almayanListesi = almayanlariBul(bursListesi, ...,",
        "&almayanSayisi, &toplamAlinmayan);"], mono_lines=True, font_size=13.8)
    d.diamond(cx, 1040, 340, 96, ["almayanListesi == NULL ?"], mono_lines=True, font_size=14.8)
    d.rect(ex, 1040, 300, 70, ["free(bursListesi);", "free(verilenListesi);"], kind="err", mono_lines=True, font_size=14.5)
    d.oval(ex, 1125, 175, 42, ["return 1"], kind="end", font_size=15)

    d.subroutine(cx, 1175, 510, 68, [
        'ok = almayanlariDosyayaYaz("almayan.txt",', "almayanListesi, almayanSayisi, toplam);"], mono_lines=True, font_size=13.6)
    d.diamond(cx, 1295, 290, 96, ["!ok  (Yazma hatası)?"], mono_lines=True, font_size=14.8)
    d.rect(ex, 1295, 300, 82, ["free(bursListesi);", "free(verilenListesi);", "free(almayanListesi);"], kind="err", mono_lines=True, font_size=14)
    d.oval(ex, 1388, 175, 42, ["return 1"], kind="end", font_size=15)

    d.subroutine(cx, 1438, 490, 68, [
        "konsolaOzetYazdir(bursSayisi, verilenSayisi,",
        "almayanListesi, almayanSayisi, toplam);"], mono_lines=True, font_size=13.8)

    d.rect(cx, 1560, 520, 88, [
        "Belleği temizle (Memory Leak önleme):",
        "free(bursListesi); free(verilenListesi);",
        "free(almayanListesi);",
    ], mono_lines={1, 2}, font_size=14)

    d.oval(cx, 1690, 260, 58, ["return 0 (Başarılı)"], kind="ok", font_size=18)

    # Edges
    d.arrow([(cx, 226), (cx, 258)])
    d.arrow([(cx, 332), (cx, 376)])
    d.arrow([(cx, 444), (cx, 482)])
    d.arrow([(cx + 155, 530), (ex - 150, 530)], color=PALETTE["no"], marker="arrow-red", label="Evet", label_pos=(622, 530))
    d.arrow([(ex, 562), (ex, 589)], color=PALETTE["no"], marker="arrow-red")
    d.arrow([(cx, 578), (cx, 631)], color=PALETTE["yes"], marker="arrow-green", label="Hayır", label_pos=(cx, 604))

    d.arrow([(cx, 699), (cx, 737)])
    d.arrow([(cx + 165, 785), (ex - 150, 785)], color=PALETTE["no"], marker="arrow-red", label="Evet", label_pos=(628, 785))
    d.arrow([(ex, 820), (ex, 849)], color=PALETTE["no"], marker="arrow-red")
    d.arrow([(cx, 833), (cx, 886)], color=PALETTE["yes"], marker="arrow-green", label="Hayır", label_pos=(cx, 860))

    d.arrow([(cx, 954), (cx, 992)])
    d.arrow([(cx + 170, 1040), (ex - 150, 1040)], color=PALETTE["no"], marker="arrow-red", label="Evet", label_pos=(630, 1040))
    d.arrow([(ex, 1075), (ex, 1104)], color=PALETTE["no"], marker="arrow-red")
    d.arrow([(cx, 1088), (cx, 1141)], color=PALETTE["yes"], marker="arrow-green", label="Hayır", label_pos=(cx, 1114))

    d.arrow([(cx, 1209), (cx, 1247)])
    d.arrow([(cx + 145, 1295), (ex - 150, 1295)], color=PALETTE["no"], marker="arrow-red", label="Evet", label_pos=(618, 1295))
    d.arrow([(ex, 1336), (ex, 1367)], color=PALETTE["no"], marker="arrow-red")
    d.arrow([(cx, 1343), (cx, 1404)], color=PALETTE["yes"], marker="arrow-green", label="Hayır", label_pos=(cx, 1373))

    d.arrow([(cx, 1472), (cx, 1521)])
    d.arrow([(cx, 1599), (cx, 1661)])
    return d


def build_index(items):
    # Master HyperFrames composition (1080x1920) playing all 6 sub-compositions in sequence (30s total)
    sub_divs = []
    for i, (fname, comp_id, title) in enumerate(items):
        start = i * 5
        sub_divs.append(
            f'      <div\n'
            f'        id="scene-{i+1}"\n'
            f'        class="clip"\n'
            f'        data-composition-id="{comp_id}"\n'
            f'        data-composition-src="compositions/{fname}"\n'
            f'        data-start="{start}"\n'
            f'        data-duration="5"\n'
            f'        data-track-index="0"\n'
            f'      ></div>'
        )
    return f"""<!doctype html>
<html lang="tr" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>Burs Takip Programı - Tüm Fonksiyon Akış Şemaları (HyperFrames)</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: {PALETTE['bg']}; }}
      #root {{ position: relative; width: {W}px; height: {H}px; background: {PALETTE['bg']}; }}
      .clip {{ position: absolute; inset: 0; width: {W}px; height: {H}px; }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{len(items)*5}"
      data-width="{W}"
      data-height="{H}"
    >
{chr(10).join(sub_divs)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""


def main():
    builders = [
        ("01_dosyadanOgrenciOku.html", build_01),
        ("02_odemeYapildiMi.html", build_02),
        ("03_almayanlariBul.html", build_03),
        ("04_almayanlariDosyayaYaz.html", build_04),
        ("05_konsolaOzetYazdir.html", build_05),
        ("06_main.html", build_06),
    ]
    index_items = []
    for fname, fn in builders:
        diag = fn()
        out_path = os.path.join(COMP_DIR, fname)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(diag.render_html(duration=5.0))
        index_items.append((fname, diag.comp_id, diag.title))
        print(f"Wrote {out_path} ({len(diag.nodes)} nodes, {len(diag.edges)} edges)")

    idx_path = os.path.join(ROOT, "index.html")
    with open(idx_path, "w", encoding="utf-8") as f:
        f.write(build_index(index_items))
    print(f"Wrote {idx_path}")


if __name__ == "__main__":
    main()
