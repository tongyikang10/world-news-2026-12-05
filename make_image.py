#!/usr/bin/env python3
"""Render 'The World in One Day — Saturday, 5 December 2026' as a
1024x1024 newspaper front page (entry.png) with Pillow.

Six verified stories of 5 December 2026 (sources noted per story):
  1. Bitcoin flash crash (BitKan, CoinDesk, TheStreet)
  2. US F-16 down near Hormuz (Reuters, CNN, AP)
  3. Putin skips Florida G20 (NHK, AFP)
  4. Lagarde elected WEF chair (WEF, Reuters)
  5. Strongest El Nino on record (WMO, UN News)
  6. Rome's Sette Sale cistern opens (AP)
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
INK = (24, 22, 20)
GREY = (92, 86, 78)
RULE = (24, 22, 20)
ACCENT = (150, 30, 30)

SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def centered(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def hrule(draw, x0, x1, y, width=2):
    draw.line([(x0, y), (x1, y)], fill=RULE, width=width)


LEAD = {
    "kicker": "MARKETS · CRYPTO",
    "headline": "Bitcoin's worst week since FTX: flash crash to $41.5k",
    "body": (
        "Bitcoin plunged to $41,541 in five minutes early Saturday "
        "(Beijing time), capping a 30% slide in 45 hours, before "
        "recovering to about $44,000. The Crypto Fear & Greed Index "
        "fell to 6, near its record low, as some $3.7 billion in "
        "positions were liquidated in 24 hours."
    ),
    # (label, USD) points for the mini chart, from BitKan/Finnhub data
    "chart": [("Dec 3 high", 59642), ("Dec 4", 52853),
              ("Dec 5 low", 41541), ("Dec 5", 44409)],
}

STORIES = [
    {
        "kicker": "MIDDLE EAST · MILITARY",
        "headline": "US F-16 down near Hormuz; pilot saved by drone boat",
        "body": (
            "An American F-16 went down near the Strait of Hormuz "
            "after an emergency ejection off Oman. A Saronic Corsair "
            "drone boat pulled the pilot from the water — the second "
            "such rescue of the Iran war. The Pentagon treats the "
            "loss as a probable shoot-down."
        ),
    },
    {
        "kicker": "POLITICS · DIPLOMACY",
        "headline": "Putin to skip Trump's Florida G20 summit",
        "body": (
            "President Trump said Vladimir Putin will not attend the "
            "G20 summit at his Doral resort on Dec 14–15. The Kremlin "
            "confirmed Foreign Minister Sergey Lavrov will lead "
            "Russia's delegation instead, dimming hopes of a Ukraine "
            "breakthrough."
        ),
    },
    {
        "kicker": "ECONOMY · INSTITUTIONS",
        "headline": "Lagarde chosen to chair the World Economic Forum",
        "body": (
            "The WEF board voted unanimously to offer its chair to "
            "outgoing ECB President Christine Lagarde, succeeding "
            "founder Klaus Schwab. She plans to accept, subject to "
            "ECB ethics approval, starting in late March."
        ),
    },
    {
        "kicker": "SCIENCE · CLIMATE",
        "headline": "Strongest El Niño on record, UN warns",
        "body": (
            "The WMO says the current El Niño is the strongest since "
            "modern records began in 1950 and will peak in "
            "December–January. Pacific sea-surface temperatures are "
            "forecast 3.7°C above normal; impacts will be felt well "
            "into 2027."
        ),
    },
    {
        "kicker": "CULTURE · ITALY",
        "headline": "Ancient Rome's giant cistern opens to the public",
        "body": (
            "Rome's 2nd-century Sette Sale cistern, which once held "
            "6 million litres of water for the Baths of Trajan, opens "
            "to visitors this weekend after a €3 million restoration. "
            "Its nine vaulted galleries stretch up to 40 metres."
        ),
    },
]


def draw_chart(draw, box, points):
    """Small price polyline with labelled endpoints."""
    x0, y0, x1, y1 = box
    vals = [v for _, v in points]
    lo, hi = min(vals) * 0.97, max(vals) * 1.01
    pad = 6
    step = (x1 - x0 - 2 * pad) / (len(points) - 1)
    pts = []
    for i, (_, v) in enumerate(points):
        px = x0 + pad + i * step
        py = y1 - pad - (v - lo) / (hi - lo) * (y1 - y0 - 2 * pad)
        pts.append((px, py))
    draw.rectangle(box, outline=RULE, width=2)
    draw.line(pts, fill=ACCENT, width=4, joint="curve")
    for px, py in pts:
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=ACCENT)
    small = font(SANS, 15)
    bold = font(SANS_BOLD, 16)
    for (label, v), (px, py) in zip(points, pts):
        txt = f"${v:,}"
        tw = draw.textlength(txt, font=bold)
        tx = min(max(px - tw / 2, x0 + 4), x1 - tw - 4)
        ty = py - 26 if py - 26 > y0 + 2 else py + 10
        draw.text((tx, ty), txt, font=bold, fill=INK)
        lw = draw.textlength(label, font=small)
        lx = min(max(px - lw / 2, x0 + 4), x1 - lw - 4)
        draw.text((lx, y1 + 6), label, font=small, fill=GREY)


def story_block(draw, x, y, w, story, head_size, body_size):
    """Draw kicker + headline + body; return the y just below."""
    kicker_f = font(SANS_BOLD, 14)
    head_f = font(SERIF_BOLD, head_size)
    body_f = font(SERIF, body_size)
    draw.text((x, y), story["kicker"], font=kicker_f, fill=ACCENT)
    y += 20
    y = draw_lines(draw, x, y, wrap(draw, story["headline"], head_f, w),
                   head_f, INK, head_size + 4)
    y += 3
    y = draw_lines(draw, x, y, wrap(draw, story["body"], body_f, w),
                   body_f, INK, body_size + 5)
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 44  # page margin
    right = W - m

    # ---- Masthead -------------------------------------------------
    d.rectangle([10, 10, W - 11, H - 11], outline=RULE, width=3)
    y = 24
    centered(d, W / 2, y, "THE WORLD IN ONE DAY",
             font(SERIF_BLACK, 58), INK)
    y += 72
    hrule(d, m, right, y, width=3)
    y += 10
    centered(d, W / 2, y, "Saturday, 5 December 2026",
             font(SERIF_BOLD, 30), INK)
    y += 40
    centered(d, W / 2, y, "The day's world news on one page",
             font(SERIF, 18), GREY)
    y += 28
    hrule(d, m, right, y, width=2)
    y += 14

    # ---- Lead story (Bitcoin) -------------------------------------
    text_w = 560
    lead_bottom = story_block(d, m, y, text_w, LEAD, 36, 19)
    chart_box = (m + text_w + 24, y + 26, right, y + 180)
    draw_chart(d, chart_box, LEAD["chart"])
    y = max(lead_bottom, chart_box[3] + 28) + 8
    hrule(d, m, right, y, width=2)
    y += 14

    # ---- Five secondary stories, two columns ----------------------
    col_w = (right - m - 28) // 2
    col_x = [m, m + col_w + 28]
    # left column: stories 0, 2, 4 ; right column: stories 1, 3
    order = [(0, 0), (2, 0), (4, 0), (1, 1), (3, 1)]
    col_y = [y, y]
    for idx, col in order:
        if col_y[col] > y:
            hrule(d, col_x[col], col_x[col] + col_w, col_y[col] - 6, 1)
            col_y[col] += 8
        col_y[col] = story_block(d, col_x[col], col_y[col], col_w,
                                 STORIES[idx], 22, 16) + 10
    # vertical divider between the columns
    d.line([(m + col_w + 14, y), (m + col_w + 14, max(col_y))],
           fill=RULE, width=1)

    # ---- Footer ----------------------------------------------------
    fy = max(col_y) + 2
    hrule(d, m, right, fy, width=2)
    centered(d, W / 2, fy + 8,
             "Sources: BitKan · CoinDesk · Reuters · AP · NHK · WEF · WMO",
             font(SANS, 16), GREY)

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
