import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

# ── COLORS ────────────────────────────────────────────────────────────────────
NAVY       = HexColor("#0B1120")
NAVY_LIGHT = HexColor("#131D30")
NAVY_CARD  = HexColor("#1A2640")
GOLD       = HexColor("#C9A84C")
GOLD_LIGHT = HexColor("#E8C97A")
TEAL       = HexColor("#00C2A8")
RED_SOFT   = HexColor("#E05C5C")
PURPLE     = HexColor("#9B72CF")
WHITE      = HexColor("#FFFFFF")
GREY       = HexColor("#A8B4C4")
GREEN      = HexColor("#48BB78")
ORANGE     = HexColor("#ED8936")

W, H    = A4          # 595 x 842
M       = 28          # margin
IW      = W - M * 2  # inner width ~539


# ── PRIMITIVES ────────────────────────────────────────────────────────────────

def bg(c):
    c.setFillColor(NAVY);  c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(GOLD);  c.rect(0, H-4, W, 4, fill=1, stroke=0)
    c.setFillColor(NAVY_LIGHT); c.rect(0, 0, 8, H, fill=1, stroke=0)
    c.setFillColor(GOLD);  c.rect(0, 0, 3, H, fill=1, stroke=0)

def rr(c, x, y, w, h, r=5, fill=None, stroke=None, sw=0.8):
    c.saveState()
    if fill:   c.setFillColor(fill)
    if stroke: c.setStrokeColor(stroke); c.setLineWidth(sw)
    c.roundRect(x, y, w, h, r, fill=1 if fill else 0, stroke=1 if stroke else 0)
    c.restoreState()

def t(c, x, y, text, font="Helvetica", sz=9, col=WHITE, align="left"):
    c.saveState(); c.setFont(font, sz); c.setFillColor(col)
    s = str(text)
    tw = c.stringWidth(s, font, sz)
    if align == "center": c.drawString(x - tw/2, y, s)
    elif align == "right": c.drawString(x - tw, y, s)
    else: c.drawString(x, y, s)
    c.restoreState()

def tc(c, x, y, w, text, font="Helvetica", sz=9, col=WHITE):
    c.saveState(); c.setFont(font, sz); c.setFillColor(col)
    tw = c.stringWidth(str(text), font, sz)
    c.drawString(x + (w - tw)/2, y, str(text))
    c.restoreState()

def hl(c, x1, y, x2, col=GOLD, lw=0.7):
    c.saveState(); c.setStrokeColor(col); c.setLineWidth(lw)
    c.line(x1, y, x2, y); c.restoreState()

def sc(s):
    if s >= 75:   return GREEN
    elif s >= 50: return GOLD
    elif s >= 25: return ORANGE
    else:         return RED_SOFT

def wraplines(c, text, font, sz, maxw):
    words = text.split(); lines = []; line = ""
    for w in words:
        test = (line+" "+w).strip()
        if c.stringWidth(test, font, sz) <= maxw: line = test
        else:
            if line: lines.append(line)
            line = w
    if line: lines.append(line)
    return lines

def sec_head(c, y, title):
    c.setFillColor(GOLD); c.rect(M, y-2, 4, 13, fill=1, stroke=0)
    t(c, M+9, y+1, title, "Helvetica-Bold", 9, GOLD_LIGHT)
    return y - 20

def footer(c, pg):
    c.setFillColor(NAVY_LIGHT); c.rect(0, 0, W, 24, fill=1, stroke=0)
    hl(c, 0, 24, W, GOLD, 0.5)
    t(c, M, 8, "AI Resume Analyzer  \xb7  ATS Simulation & Career Intelligence", "Helvetica", 6.5, GREY)
    t(c, W-M, 8, f"Page {pg} of 2", "Helvetica", 6.5, GREY, align="right")


# ── MAIN ──────────────────────────────────────────────────────────────────────

def generate_pdf_report(role, match_score, ats_score_val,
                        matched, missing, roadmap, learning_resources=None):

    ts        = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(os.getcwd(), f"ATS_Report_{ts}.pdf")
    c         = canvas.Canvas(file_path, pagesize=A4)
    matched   = list(matched) if matched else []
    missing   = list(missing) if missing else []

    # ══════════════════════════════════════════════════
    # PAGE 1  Header · Scores · Skills · Roadmap
    # ══════════════════════════════════════════════════
    bg(c)

    # HEADER
    hy = H - 92
    rr(c, M, hy, IW, 72, r=8, fill=NAVY_CARD)
    c.setFillColor(GOLD); c.rect(44, hy+20, 26, 26, fill=1, stroke=0)
    c.setFillColor(NAVY_CARD); c.setFont("Helvetica-Bold", 11); c.drawString(49, hy+29, "AI")
    t(c, 82, hy+42, "AI-POWERED RESUME ANALYZER", "Helvetica-Bold", 14, WHITE)
    t(c, 82, hy+25, "ATS Evaluation & Career Intelligence Report", "Helvetica", 8.5, GREY)
    t(c, W-M-4, hy+25, datetime.now().strftime("%d %B %Y  |  %H:%M"), "Helvetica", 7.5, GREY, align="right")
    hl(c, M, hy-8, W-M, GOLD, 0.8)

    # ROLE BANNER
    ry = hy - 48
    rr(c, M, ry, IW, 32, r=5, fill=GOLD)
    tc(c, M, ry+10, IW, f"DETECTED ROLE  \xb7  {role.upper()}", "Helvetica-Bold", 10.5, NAVY)

    # SCORE CARDS
    ct = ry - 14
    ch = 102; cw = (IW-8)/2

    def score_card(x, heading, score, lbl):
        col = sc(score)
        rr(c, x, ct-ch, cw, ch, r=7, fill=NAVY_CARD)
        c.setFillColor(col); c.roundRect(x, ct-3, cw, 3, 1, fill=1, stroke=0)
        tc(c, x, ct-19, cw, heading,        "Helvetica-Bold", 7.5, GREY)
        tc(c, x, ct-56, cw, f"{score}%",    "Helvetica-Bold", 32,  col)
        tc(c, x, ct-73, cw, lbl,            "Helvetica-Bold", 7.5, col)

    def ml(s):
        return ("STRONG MATCH" if s>=75 else "MODERATE MATCH" if s>=50
                else "WEAK MATCH" if s>=25 else "LOW MATCH")
    def al(s):
        return ("EXCELLENT" if s>=80 else "GOOD" if s>=60
                else "AVERAGE" if s>=40 else "POOR" if s>=20 else "VERY POOR")

    score_card(M,          "RESUME \u2014 JD MATCH", match_score,   ml(match_score))
    score_card(M+cw+8,     "ATS COMPATIBILITY",      ats_score_val, al(ats_score_val))

    # STAT PILLS
    st = ct - ch - 14; sh = 48; sw3 = (IW-8)/3
    stats = [("MATCHED", str(len(matched)), GREEN),
             ("MISSING",  str(len(missing)),  RED_SOFT),
             ("TOTAL",    str(len(matched)+len(missing)), GOLD)]
    for i, (lbl, val, col) in enumerate(stats):
        sx = M + i*(sw3+4)
        rr(c, sx, st-sh, sw3, sh, r=5, fill=NAVY_CARD)
        c.setFillColor(col); c.rect(sx, st-sh, sw3, 3, fill=1, stroke=0)
        tc(c, sx, st-20, sw3, val, "Helvetica-Bold", 20, col)
        tc(c, sx, st-33, sw3, lbl, "Helvetica",       6.5, GREY)

    # SKILL BREAKDOWN
    y = st - sh - 18
    y = sec_head(c, y, "SKILL MATCH BREAKDOWN")

    cmid = M + IW/2; cw2 = IW/2 - 6; rh = 18
    ly = y - 2; ry2 = y - 2
    t(c, M+4,    ly+2, "\u2713  MATCHED", "Helvetica-Bold", 7.5, GREEN)
    t(c, cmid+4, ry2+2, "\u2717  MISSING", "Helvetica-Bold", 7.5, RED_SOFT)
    ly -= 14; ry2 -= 14

    for skill in (matched[:8] if matched else []):
        if ly < 58: break
        rr(c, M, ly-12, cw2, 14, r=2, fill=NAVY_CARD)
        c.setFillColor(GREEN); c.rect(M, ly-12, 3, 14, fill=1, stroke=0)
        t(c, M+7, ly-6, skill.title(), "Helvetica", 7.5, WHITE)
        ly -= rh
    if not matched:
        t(c, M+4, ly-4, "None detected", "Helvetica", 7.5, GREY); ly -= rh

    for skill in (missing[:8] if missing else []):
        if ry2 < 58: break
        rr(c, cmid, ry2-12, cw2, 14, r=2, fill=NAVY_CARD)
        c.setFillColor(RED_SOFT); c.rect(cmid, ry2-12, 3, 14, fill=1, stroke=0)
        t(c, cmid+7, ry2-6, skill.title(), "Helvetica", 7.5, WHITE)
        ry2 -= rh
    if not missing:
        t(c, cmid+4, ry2-4, "No critical gaps!", "Helvetica", 7.5, GREEN); ry2 -= rh

    # AI FEEDBACK BOX
    fb_y = min(ly, ry2) - 12
    if match_score >= 75:
        fb = f"Strong match for {role}. Focus on advanced projects and measurable achievements."
    elif match_score >= 50:
        ms = ', '.join(missing[:3]) if missing else "key skill areas"
        fb = f"Moderate alignment for {role}. Strengthening {ms} will boost your profile significantly."
    elif match_score >= 25:
        fb = f"Weak alignment for {role}. Build the missing skills through courses and add relevant projects."
    else:
        fb = f"Low alignment ({match_score}%) for {role}. Restructure resume, strengthen core skills, add role-specific keywords."

    fb_lines = wraplines(c, fb, "Helvetica", 7.5, IW-20)
    fb_h = max(38, 18 + len(fb_lines)*11)
    if fb_y - fb_h > 50:
        rr(c, M, fb_y-fb_h, IW, fb_h, r=5, fill=NAVY_CARD, stroke=GOLD, sw=0.5)
        c.setFillColor(GOLD); c.rect(M, fb_y-fb_h, 3, fb_h, fill=1, stroke=0)
        t(c, M+9, fb_y-13, "AI FEEDBACK", "Helvetica-Bold", 7.5, GOLD)
        for li, ln in enumerate(fb_lines):
            t(c, M+9, fb_y-24-li*11, ln, "Helvetica", 7.5, GREY)
        fb_y = fb_y - fb_h

    # FULL ROADMAP on Page 1
    rm_y = fb_y - 14
    if rm_y > 50 and roadmap:
        rm_y = sec_head(c, rm_y, "PERSONALIZED LEARNING ROADMAP")

        phase_map = {"Phase 1": TEAL, "Phase 2": GOLD, "Phase 3": PURPLE}
        cur_col   = TEAL

        for step in roadmap:
            if rm_y < 35: break
            is_phase = any(pk in step for pk in phase_map)
            if is_phase:
                for pk, pv in phase_map.items():
                    if pk in step: cur_col = pv; break
                clean = step
                for e in ["📘 ","🚀 ","🛠️ ","📘","🚀","🛠️"]: clean = clean.replace(e,"")
                clean = clean.strip()
                rm_y -= 4
                rr(c, M, rm_y-13, IW, 15, r=2, fill=NAVY_CARD)
                c.setFillColor(cur_col); c.rect(M, rm_y-13, 3, 15, fill=1, stroke=0)
                t(c, M+9, rm_y-7, clean, "Helvetica-Bold", 8, cur_col)
                rm_y -= 19
            else:
                rr(c, M+6, rm_y-11, IW-12, 13, r=2, fill=NAVY_CARD)
                c.setFillColor(cur_col); c.rect(M+6, rm_y-11, 3, 13, fill=1, stroke=0)
                c.setFillColor(cur_col); c.circle(M+15, rm_y-5, 2, fill=1, stroke=0)
                t(c, M+22, rm_y-7, step, "Helvetica", 7.5, WHITE)
                rm_y -= 16

    footer(c, 1)

    # ══════════════════════════════════════════════════
    # PAGE 2  Resources + Career Insight
    # ══════════════════════════════════════════════════
    c.showPage(); bg(c)

    # Mini header
    rr(c, M, H-56, IW, 40, r=5, fill=NAVY_CARD)
    t(c, M+12, H-28, "AI-POWERED RESUME ANALYZER", "Helvetica-Bold", 9.5, GOLD)
    t(c, M+12, H-44, "Learning Resources & Career Insight", "Helvetica", 8, GREY)
    hl(c, M, H-62, W-M, GOLD, 0.8)

    y2 = H - 78

    # LEARNING RESOURCES
    if learning_resources:
        y2 = sec_head(c, y2, "LEARNING RESOURCES & RECOMMENDATIONS")
        for item in learning_resources:
            if y2 < 95: break
            skill    = item.get("skill","").title()
            youtube  = item.get("youtube","")
            course   = item.get("course","")
            linkedin = item.get("linkedin","")

            ch2 = 58
            rr(c, M, y2-ch2, IW, ch2, r=5, fill=NAVY_CARD)
            hl(c, M, y2, W-M, GOLD, 1.5)
            t(c, M+10, y2-15, skill, "Helvetica-Bold", 9, GOLD_LIGHT)

            by = y2-32; bh = 14; bw = 72; bg2 = 8

            c.setFillColor(RED_SOFT)
            c.roundRect(M+10, by-bh, bw, bh, 2, fill=1, stroke=0)
            tc(c, M+10, by-10, bw, "Play  YouTube", "Helvetica-Bold", 7, WHITE)
            c.linkURL(youtube, (M+10, by-bh, M+10+bw, by))

            bx2 = M+10+bw+bg2
            c.setFillColor(TEAL)
            c.roundRect(bx2, by-bh, bw, bh, 2, fill=1, stroke=0)
            tc(c, bx2, by-10, bw, "Course", "Helvetica-Bold", 7, WHITE)
            c.linkURL(course, (bx2, by-bh, bx2+bw, by))

            bx3 = bx2+bw+bg2
            c.setFillColor(HexColor("#0077B5"))
            c.roundRect(bx3, by-bh, bw, bh, 2, fill=1, stroke=0)
            tc(c, bx3, by-10, bw, "LinkedIn", "Helvetica-Bold", 7, WHITE)
            c.linkURL(linkedin, (bx3, by-bh, bx3+bw, by))

            yt_s = (youtube[:75]+"...") if len(youtube)>75 else youtube
            t(c, M+10, y2-50, yt_s, "Helvetica", 6, GREY)
            y2 -= ch2 + 8

    # CAREER INSIGHT
    if y2 > 90:
        y2 -= 8
        insight = (
            f"For the {role} role, recruiters prioritize strong fundamentals, "
            f"problem-solving skills, and real-world experience. Consistent learning "
            f"combined with quality projects will significantly improve your long-term "
            f"career growth and ATS visibility."
        )
        ins_lines = wraplines(c, insight, "Helvetica", 8, IW-22)
        ins_h = max(50, 22 + len(ins_lines)*12)
        if y2 - ins_h > 26:
            rr(c, M, y2-ins_h, IW, ins_h, r=5, fill=NAVY_CARD, stroke=GOLD, sw=0.6)
            c.setFillColor(GOLD); c.rect(M, y2-ins_h, 3, ins_h, fill=1, stroke=0)
            t(c, M+10, y2-14, "CAREER GROWTH INSIGHT", "Helvetica-Bold", 8, GOLD)
            for li, ln in enumerate(ins_lines):
                t(c, M+10, y2-26-li*12, ln, "Helvetica", 8, GREY)

    footer(c, 2)
    c.save()
    return file_path