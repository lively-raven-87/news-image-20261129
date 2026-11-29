#!/usr/bin/env python3
"""Draw the 29 November 2026 news broadsheet (1024x1024 PNG)."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PAPER = (248, 244, 236)
INK = (20, 20, 20)
RED = (178, 34, 34)
GREY = (90, 86, 78)
RULE = (40, 40, 40)
SEA = (196, 222, 232)
LAND = (232, 222, 196)
DARK = (26, 26, 26)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, color=INK):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def headline(draw, x, y, text, fnt, max_w, leading):
    return para(draw, x, y, text, fnt, max_w, leading)


def rule(draw, x0, x1, y, width=1, color=RULE):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def main():
    img = Image.new("RGB", (1024, 1024), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    f_mast = font(SERIF_B, 74)
    title = "THE WORLD"
    tw = d.textlength(title, font=f_mast)
    d.text(((1024 - tw) / 2, 14), title, font=f_mast, fill=INK)
    f_date = font(SANS_B, 16)
    dateline = "SUNDAY 29 NOVEMBER 2026  \u2022  WORLD NEWS IN ONE PAGE"
    dw = d.textlength(dateline, font=f_date)
    d.text(((1024 - dw) / 2, 100), dateline, font=f_date, fill=RED)
    rule(d, 24, 1000, 124, 3)

    # ---- Lead story (left) ----
    lx, lw = 24, 596
    y = 140
    f_kick = font(SANS_B, 14)
    d.text((lx, y), "LEAD  \u2022  GULF CRISIS", font=f_kick, fill=RED)
    y += 26
    f_head = font(SERIF_B, 40)
    y = headline(d, lx, y, "MISSILES OVER RIYADH:", f_head, lw, 46)
    y = headline(d, lx, y, "HOUTHI WAR ESCALATES", f_head, lw, 46)
    y += 8
    f_sub = font(SERIF, 19)
    y = para(d, lx, y,
             "Coalition downs three missiles aimed at Riyadh and the "
             "Eastern Province; alerts sound, then the all-clear.",
             f_sub, lw, 25, color=(50, 50, 50))
    y += 10
    rule(d, lx, lx + lw, y, 1, color=GREY)
    y += 10
    f_body = font(SERIF, 14)
    y = para(d, lx, y,
             "Saudi-led coalition forces intercepted and destroyed three "
             "Houthi ballistic missiles heading for Riyadh and the "
             "Eastern Province on Sunday. Alerts sounded in Riyadh, "
             "Al-Ahsa and Abqaiq before the all-clear.",
             f_body, lw, 18)
    y += 6
    y = para(d, lx, y,
             "Houthi spokesman Yahya Saree CLAIMED five operations in "
             "48 hours \u2014 a \u201cdirect hit\u201d on King Khalid "
             "International Airport, two radars disabled in Abha and "
             "Khamis Mushait, and fires at the Jazan refinery and "
             "Hawiyah gas plant. Riyadh has not confirmed any damage; "
             "the claims are unverified.",
             f_body, lw, 18)
    y += 6
    y = para(d, lx, y,
             "On Saturday, four missiles were intercepted. On 26 Nov a "
             "projectile hit the Aramco refinery at Jazan, killing one "
             "Nepalese worker; satellite images showed smoke over Ras "
             "Tanura on 25 Nov.",
             f_body, lw, 18)

    # ---- Gulf map panel (right) ----
    mx0, mx1, my0, my1 = 640, 1000, 140, 516
    d.rectangle([mx0, my0, mx1, my1], outline=RULE, width=2, fill=(255, 255, 255))
    f_mapt = font(SANS_B, 13)
    d.text((mx0 + 12, my0 + 10), "THE GULF \u2014 WHERE IT HAPPENED",
           font=f_mapt, fill=INK)
    rule(d, mx0 + 12, mx1 - 12, my0 + 34, 1, color=GREY)
    # Map area
    ax0, ay0, ax1, ay1 = mx0 + 12, my0 + 44, mx1 - 12, my1 - 34
    d.rectangle([ax0, ay0, ax1, ay1], outline=GREY, width=1, fill=LAND)
    # Sea: polygon east of the coastline
    coast = [(ax0 + 150, ay0), (ax0 + 175, ay0 + 60), (ax0 + 160, ay0 + 120),
             (ax0 + 185, ay0 + 180), (ax0 + 170, ay0 + 240),
             (ax0 + 195, ay0 + 288), (ax0 + 195, ay1)]
    sea_poly = coast + [(ax1, ay1), (ax1, ay0)]
    d.polygon(sea_poly, fill=SEA)
    d.line(coast, fill=(60, 90, 110), width=2)
    f_sea = font(SANS_B, 11)
    d.text((ax1 - 108, ay0 + 18), "PERSIAN GULF", font=f_sea, fill=(40, 80, 110))
    f_land = font(SANS_B, 11)
    d.text((ax0 + 14, ay0 + 130), "SAUDI", font=f_land, fill=(110, 95, 60))
    d.text((ax0 + 14, ay0 + 146), "ARABIA", font=f_land, fill=(110, 95, 60))
    f_lab = font(SANS_B, 12)
    f_dot = font(SANS_B, 11)

    def marker(px, py, label, lx_off, ly_off):
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px + lx_off, py + ly_off), label, font=f_lab, fill=INK)

    # Riyadh: inland, west of the coast
    marker(ax0 + 95, ay0 + 78, "RIYADH", 10, -7)
    # Abqaiq: on the Gulf coast
    marker(ax0 + 178, ay0 + 118, "ABQAIQ", -78, -7)
    # Hormuz: strait, far east edge
    marker(ax1 - 30, ay0 + 168, "HORMUZ", -72, -7)
    # Jazan: south-west coast
    marker(ax0 + 118, ay0 + 252, "JAZAN", 10, -7)
    f_cap = font(SANS, 11)
    d.text((mx0 + 12, my1 - 26), "Schematic map \u2014 not to scale.",
           font=f_cap, fill=GREY)

    # ---- Supporting stories: three columns ----
    rule(d, 24, 1000, 556, 3)
    cols = [
        (24, "TAIWAN VOTES",
         "KMT wins 11 of 22 mayor and county seats in Saturday's local "
         "elections; the ruling DPP takes 10, and one seat goes to an "
         "independent.",
         "Nuclear referendum PASSES: 7,434,677 yes to 4,557,768 no "
         "(62%) \u2014 ending Taiwan's nuclear phase-out."),
        (354, "SPAIN: EXIT POLL",
         "Snap general election, Sunday 29 Nov. RTVE / Sigma Dos EXIT "
         "POLL \u2014 not final results: PP 32.2% (131\u2013136 seats), "
         "PSOE 28.8% (119\u2013124), Vox 16.2% (44\u201348), Frente "
         "Amplio ~5.7% (10\u201311).",
         "PP + Vox combined: 175\u2013184 seats, against 176 needed for "
         "a majority. Turnout was higher than in 2023."),
        (684, "OPEC+ DEFERS DECISION",
         "The group defers its decision on 2027 production quotas to "
         "the 43rd Ministerial Meeting on 6 June 2027, its official "
         "communique says.",
         "Q1 2027 targets are held unchanged in principle. Iraq and "
         "Kazakhstan dispute their capacity assessments. Brent "
         "about $95\u2013$97 a barrel."),
    ]
    f_colh = font(SERIF_B, 21)
    f_colb = font(SERIF, 14)
    for cx, head, p1, p2 in cols:
        cw = 314
        cy = 572
        cy = headline(d, cx, cy, head, f_colh, cw, 26)
        cy += 6
        cy = para(d, cx, cy, p1, f_colb, cw, 19)
        cy += 8
        para(d, cx, cy, p2, f_colb, cw, 19)

    # ---- Hijack strip ----
    rule(d, 24, 1000, 826, 3)
    f_hij = font(SERIF_B, 22)
    d.text((24, 840), "PIRATES BOARD SHIP OFF YEMEN \u2014 CREW SAFE",
           font=f_hij, fill=INK)
    f_hijb = font(SERIF, 14)
    para(d, 24, 874,
         "Six Somali pirates boarded the Panama-flagged, UAE-owned MV Marsa "
         "Virgo 64 nautical miles south-west of Balhaf, Yemen, at 06:30 GMT "
         "on Saturday. All 19 crew sheltered in the citadel; the pirates "
         "left the same day and the crew are safe. Not a Houthi attack.",
         f_hijb, 952, 19)

    # ---- Ticker strip ----
    d.rectangle([0, 938, 1024, 1024], fill=DARK)
    f_tick = font(SANS, 13)
    ticker = (
        "AFGHANISTAN: mine explosives depot blast in Kunar \u2014 10 dead, "
        "110 injured, mostly children  \u2022  NETANYAHU open to Eisenkot "
        "as PM first in a unity rotation  \u2022  BLACK FRIDAY online "
        "sales $13.1bn, +11%, a record (Adobe)  \u2022  MAGNITUDE 5 quake "
        "shakes Los Angeles  \u2022  WORLD LIBERTY token falls ~50%  "
        "\u2022  SPAIN reach the Davis Cup final, beating England 2-0"
    )
    ty = 950
    for line in wrap(d, ticker, f_tick, 976):
        d.text((24, ty), line, font=f_tick, fill=(235, 235, 235))
        ty += 18

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
