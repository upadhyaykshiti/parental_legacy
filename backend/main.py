"""
Parental Legacy API - FastAPI Backend
Handles upload, analysis, dynamic generation, visualization, and PDF reporting.
"""

import io
import base64
import json
import random
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from typing import Optional

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ─────────────────────────────────────────────
# App Setup
# ─────────────────────────────────────────────
app = FastAPI(
    title="Parental Legacy API",
    description="Dynamic Parental Legacy Analysis based on birth date",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# In-memory state
# ─────────────────────────────────────────────
LIFE_FACTORS = [
    "Genetic Inheritance",
    "Constitutional Vitality",
    "Mental Patterns",
    "Intellectual Capacity",
    "Emotional Foundation",
    "Spiritual Lineage",
    "Soul Connections",
]

BASELINE_DATA = {
    "Genetic Inheritance":     {"mother": 10.233, "father": 10.719, "min": 9.333,  "max": 10.777},
    "Constitutional Vitality": {"mother": 8.198,  "father": 8.545,  "min": 8.111,  "max": 9.111},
    "Mental Patterns":         {"mother": 6.611,  "father": 6.588,  "min": 6.111,  "max": 7.111},
    "Intellectual Capacity":   {"mother": 6.316,  "father": 6.443,  "min": 6.333,  "max": 6.999},
    "Emotional Foundation":    {"mother": 7.382,  "father": 6.606,  "min": 7.111,  "max": 7.999},
    "Spiritual Lineage":       {"mother": 5.109,  "father": 5.975,  "min": 5.011,  "max": 6.011},
    "Soul Connections":        {"mother": 5.113,  "father": 6.162,  "min": 5.111,  "max": 6.222},
}

# Uploaded baseline (starts with file baseline, replaced on upload)
uploaded_data: dict = BASELINE_DATA.copy()
generated_data: Optional[dict] = None
last_birth_date: Optional[str] = None


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────
def to_d(v: float) -> Decimal:
    return Decimal(str(v))


# def distribute_100(higher_values: list[float], lower_values: list[float]) -> tuple[list[float], list[float]]:
    # """
    # Given raw higher/lower splits, scale both lists so that
    # sum(higher) + sum(lower) == exactly 100.000.

    # Floating-point approach:
    #   1. Work in Decimal arithmetic throughout.
    #   2. Compute each value to 3 decimal places.
    #   3. Give the residual (from rounding) to the largest element so
    #      the grand total is exactly 100.000.
    # """
    # n = len(higher_values)
    # total_h = sum(Decimal(str(v)) for v in higher_values)
    # total_l = sum(Decimal(str(v)) for v in lower_values)
    # grand = total_h + total_l

    # scale = Decimal("100") / grand

    # # Round each value to 3 dp
    # h_dec = [((Decimal(str(v)) * scale)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP) for v in higher_values]
    # l_dec = [((Decimal(str(v)) * scale)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP) for v in lower_values]

    # current_sum = sum(h_dec) + sum(l_dec)
    # residual = Decimal("100.000") - current_sum

    # # Add residual to the largest value in the higher group
    # max_idx = h_dec.index(max(h_dec))
    # h_dec[max_idx] += residual

    # return [float(v) for v in h_dec], [float(v) for v in l_dec]

def distribute_100(
    mother_values,
    father_values
):
    mother_values = [
        Decimal(str(v))
        for v in mother_values
    ]

    father_values = [
        Decimal(str(v))
        for v in father_values
    ]

    grand = (
        sum(mother_values)
        + sum(father_values)
    )

    scale = Decimal("100.000") / grand

    mother_values = [
        (v * scale).quantize(
            Decimal("0.001"),
            rounding=ROUND_HALF_UP
        )
        for v in mother_values
    ]

    father_values = [
        (v * scale).quantize(
            Decimal("0.001"),
            rounding=ROUND_HALF_UP
        )
        for v in father_values
    ]

    current = (
        sum(mother_values)
        + sum(father_values)
    )

    residual = (
        Decimal("100.000")
        - current
    )

    mother_total = sum(mother_values)
    father_total = sum(father_values)

    if mother_total > father_total:

        idx = mother_values.index(
            max(mother_values)
        )

        mother_values[idx] += residual

    else:

        idx = father_values.index(
            max(father_values)
        )

        father_values[idx] += residual

    return (
        [float(v) for v in mother_values],
        [float(v) for v in father_values]
    )

# def generate_factor_values(factor: str, mother_higher: bool, seed: int) -> tuple[float, float]:
    # """
    # Generate a random mother/father pair for a factor
    # such that one is strictly greater than the other,
    # and both are within [min, max] of the baseline range.
    # """
    # rng = random.Random(seed)
    # meta = BASELINE_DATA[factor]
    # lo, hi = meta["min"], meta["max"]

    # Pick total for factor proportional to baseline
    # baseline_total = meta["mother"] + meta["father"]

    # Generate total with small jitter (±5%)
    # jitter = rng.uniform(-0.05, 0.05)
    # factor_total = baseline_total * (1 + jitter)

    # Split so one side is higher
    # higher gets 51-60%, lower gets 40-49%
    # higher_fraction = rng.uniform(0.51, 0.60)
    # higher_val = factor_total * higher_fraction
    # lower_val = factor_total * (1 - higher_fraction)

    # if mother_higher:
    #     return higher_val, lower_val
    # else:
    #     return lower_val, higher_val


def generate_factor_values(
    factor: str,
    mother_higher: bool,
    seed: int
):
    rng = random.Random(seed)

    meta = uploaded_data[factor]

    min_val = float(meta["min"])
    max_val = float(meta["max"])

    if mother_higher:

        mother = rng.uniform(
            min_val,
            max_val
        )

        father = rng.uniform(
            min_val,
            mother - 0.001
        )

    else:

        father = rng.uniform(
            min_val,
            max_val
        )

        mother = rng.uniform(
            min_val,
            father - 0.001
        )

    return mother, father

def build_generated_data(birth_date: str) -> dict:
    """Build a complete factor dict for a given birth date."""
    dt = datetime.strptime(birth_date, "%Y-%m-%d")
    day = dt.day
    mother_higher = (day % 2 == 1)  # odd → mother higher

    seed = int(dt.strftime("%Y%m%d"))

    raw_mother, raw_father = [], []
    # for factor in LIFE_FACTORS:
    for i, factor in enumerate(
    uploaded_data.keys()
    ):
        m, f = generate_factor_values(factor, mother_higher, seed + LIFE_FACTORS.index(factor))
        raw_mother.append(m)
        raw_father.append(f)

    if mother_higher:
        final_mother, final_father = distribute_100(raw_mother, raw_father)
    else:
        final_father, final_mother = distribute_100(raw_father, raw_mother)

    result = {}
    for i, factor in enumerate(LIFE_FACTORS):
        m = round(final_mother[i], 3)
        f = round(final_father[i], 3)
        result[factor] = {
            "mother": m,
            "father": f,
            "total": round(m + f, 3),
            "higher": "Mother" if m > f else "Father",
        }

    grand_mother = sum(result[f]["mother"] for f in LIFE_FACTORS)
    grand_father = sum(result[f]["father"] for f in LIFE_FACTORS)

    # for factor, row in result.items():

    #     meta = uploaded_data[factor]

    #     if not (
    #         meta["min"]
    #         <= row["mother"]
    #         <= meta["max"]
    #     ):
    #         raise ValueError(
    #             f"{factor} mother out of range"
    #         )

    #     if not (
    #         meta["min"]
    #         <= row["father"]
    #         <= meta["max"]
    #     ):
    #         raise ValueError(
    #             f"{factor} father out of range"
    #         )

    assert (
        round(
            grand_mother
            + grand_father,
            3
        )
        == 100.000
    )

    return {
        "factors": result,
        "mother_total": round(grand_mother, 3),
        "father_total": round(grand_father, 3),
        "grand_total": round(grand_mother + grand_father, 3),
        "birth_date": birth_date,
        "day": day,
        "rule": "Mother values higher (odd date)" if mother_higher else "Father values higher (even date)",
    }


def parse_excel(file_bytes: bytes) -> dict:
    """Parse the uploaded Excel and return structured baseline data."""
    df = pd.read_excel(io.BytesIO(file_bytes), header=None)

    # Find the header row
    header_row = None
    for i, row in df.iterrows():
        if "LIFE FACTORS" in str(row.values):
            header_row = i
            break

    if header_row is None:
        raise ValueError("Could not find 'LIFE FACTORS' header in Excel file.")

    df.columns = df.iloc[header_row]
    df = df.iloc[header_row + 1:].reset_index(drop=True)

    result = {}
    for _, row in df.iterrows():
        factor = str(row.iloc[0]).strip()
        if factor in LIFE_FACTORS:
            try:
                result[factor] = {
                    "mother": float(row.iloc[1]),
                    "father": float(row.iloc[2]),
                    "min": float(row.iloc[4]) if len(row) > 4 else 0,
                    "max": float(row.iloc[5]) if len(row) > 5 else 0,
                }
            except (ValueError, TypeError):
                pass

    return result


def make_bar_chart(data: dict, title: str = "Mother vs Father – Life Factors") -> str:
    """Return base64 PNG of bar chart comparing Mother vs Father."""
    factors = LIFE_FACTORS
    mothers = [data[f]["mother"] for f in factors]
    fathers = [data[f]["father"] for f in factors]

    x = range(len(factors))
    width = 0.35

    fig, ax = plt.subplots(figsize=(12, 6))
    bars_m = ax.bar([i - width / 2 for i in x], mothers, width, label="Mother", color="#E91E8C", alpha=0.85)
    bars_f = ax.bar([i + width / 2 for i in x], fathers, width, label="Father", color="#1E90FF", alpha=0.85)

    ax.set_xlabel("Life Factors", fontsize=11)
    ax.set_ylabel("Value", fontsize=11)
    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.set_xticks(list(x))
    ax.set_xticklabels([f.replace(" ", "\n") for f in factors], fontsize=8)
    ax.legend(fontsize=11)
    ax.set_ylim(0, max(max(mothers), max(fathers)) * 1.2)
    ax.bar_label(bars_m, fmt="%.3f", fontsize=7, padding=2)
    ax.bar_label(bars_f, fmt="%.3f", fontsize=7, padding=2)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=120)
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()


def make_pie_chart(mother_total: float, father_total: float) -> str:
    """Return base64 PNG of pie chart showing Mother vs Father total split."""
    fig, ax = plt.subplots(figsize=(6, 6))
    labels = [f"Mother\n{mother_total:.3f}%", f"Father\n{father_total:.3f}%"]
    sizes = [mother_total, father_total]
    colors_pie = ["#E91E8C", "#1E90FF"]
    explode = (0.05, 0.05)

    wedges, texts, autotexts = ax.pie(
        sizes, explode=explode, labels=labels, colors=colors_pie,
        autopct="%1.3f%%", startangle=90, shadow=True,
        textprops={"fontsize": 11}
    )
    for at in autotexts:
        at.set_fontsize(10)

    ax.set_title("Overall Contribution Split\n(Total = 100.000)", fontsize=13, fontweight="bold")
    fig.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=120)
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()


def make_pdf_report(analysis: dict, gen: Optional[dict], bar_b64: str, pie_b64: str) -> bytes:
    """Build a comprehensive PDF report and return bytes."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle("Title2", parent=styles["Title"],
                                 fontSize=20, spaceAfter=6, textColor=colors.HexColor("#2C3E50"))
    h2 = ParagraphStyle("H2", parent=styles["Heading2"],
                        fontSize=13, textColor=colors.HexColor("#8E44AD"), spaceBefore=12, spaceAfter=6)
    normal = styles["Normal"]

    # Title
    story.append(Paragraph("Parental Legacy Analysis Report", title_style))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M:%S')}", normal))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#8E44AD")))
    story.append(Spacer(1, 0.3*cm))

    # ── Baseline Summary ──
    story.append(Paragraph("1. Baseline Analysis", h2))
    story.append(Paragraph(
        f"Mother Total: <b>{analysis['mother_total']:.3f}</b> &nbsp;&nbsp; "
        f"Father Total: <b>{analysis['father_total']:.3f}</b> &nbsp;&nbsp; "
        f"Grand Total: <b>{analysis['grand_total']:.3f}</b>", normal))
    story.append(Spacer(1, 0.2*cm))

    # Highest / Lowest
    story.append(Paragraph(f"Mother – Highest Factor: <b>{analysis['mother_highest']}</b> "
                            f"({analysis['mother_highest_val']:.3f}) | "
                            f"Lowest: <b>{analysis['mother_lowest']}</b> "
                            f"({analysis['mother_lowest_val']:.3f})", normal))
    story.append(Paragraph(f"Father – Highest Factor: <b>{analysis['father_highest']}</b> "
                            f"({analysis['father_highest_val']:.3f}) | "
                            f"Lowest: <b>{analysis['father_lowest']}</b> "
                            f"({analysis['father_lowest_val']:.3f})", normal))
    story.append(Spacer(1, 0.3*cm))

    # Factor comparison table
    tbl_data = [["Life Factor", "Mother", "Father", "Total", "Higher"]]
    for f in LIFE_FACTORS:
        row_d = analysis["comparison"][f]
        tbl_data.append([f, f"{row_d['mother']:.3f}", f"{row_d['father']:.3f}",
                          f"{row_d['total']:.3f}", row_d["higher"]])
    tbl_data.append(["TOTAL",
                      f"{analysis['mother_total']:.3f}",
                      f"{analysis['father_total']:.3f}",
                      f"{analysis['grand_total']:.3f}", ""])

    tbl = Table(tbl_data, colWidths=[5*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2.5*cm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#8E44AD")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#ECF0F1")),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#F8F9FA")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 0.4*cm))

    # ── Generated Data ──
    if gen:
        story.append(Paragraph("2. Dynamically Generated Data", h2))
        story.append(Paragraph(
            f"Birth Date: <b>{gen['birth_date']}</b> (Day {gen['day']}) – <b>{gen['rule']}</b>", normal))
        story.append(Spacer(1, 0.2*cm))

        g_tbl_data = [["Life Factor", "Mother", "Father", "Total", "Higher"]]
        for f in LIFE_FACTORS:
            row_d = gen["factors"][f]
            g_tbl_data.append([f, f"{row_d['mother']:.3f}", f"{row_d['father']:.3f}",
                                f"{row_d['total']:.3f}", row_d["higher"]])
        g_tbl_data.append(["TOTAL",
                            f"{gen['mother_total']:.3f}",
                            f"{gen['father_total']:.3f}",
                            f"{gen['grand_total']:.3f}", ""])

        g_tbl = Table(g_tbl_data, colWidths=[5*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2.5*cm])
        g_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1ABC9C")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#ECF0F1")),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#F0FFF4")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("PADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(g_tbl)
        story.append(Spacer(1, 0.4*cm))

    # ── Charts ──
    story.append(Paragraph("3. Visual Analysis", h2))

    def b64_to_img(b64_str: str, w: float, h: float) -> RLImage:
        img_bytes = base64.b64decode(b64_str)
        img_buf = io.BytesIO(img_bytes)
        return RLImage(img_buf, width=w*cm, height=h*cm)

    story.append(Paragraph("Bar Chart – Mother vs Father per Life Factor", normal))
    story.append(Spacer(1, 0.2*cm))
    story.append(b64_to_img(bar_b64, 15, 7.5))
    story.append(Spacer(1, 0.4*cm))
    story.append(Paragraph("Pie Chart – Overall Total Contribution Split", normal))
    story.append(Spacer(1, 0.2*cm))
    story.append(b64_to_img(pie_b64, 9, 9))

    # ── Methodology ──
    story.append(Spacer(1, 0.4*cm))
    story.append(Paragraph("4. Methodology & Floating-Point Handling", h2))
    story.append(Paragraph(
        "All arithmetic is performed using Python's <b>Decimal</b> module with "
        "ROUND_HALF_UP rounding to 3 decimal places. After proportional scaling, "
        "any residual (caused by rounding) is added to the largest value in the "
        "dominant parent group. This guarantees that "
        "sum(Mother) + sum(Father) = <b>exactly 100.000</b> in every case.", normal))

    doc.build(story)
    buf.seek(0)
    return buf.read()


def get_analysis_payload(data: dict) -> dict:
    """Build the /analyze JSON response from factor data."""
    mothers = {f: data[f]["mother"] for f in LIFE_FACTORS}
    fathers = {f: data[f]["father"] for f in LIFE_FACTORS}

    mother_total = round(sum(mothers.values()), 3)
    father_total = round(sum(fathers.values()), 3)
    grand_total  = round(mother_total + father_total, 3)

    valid = abs(grand_total - 100.0) < 0.001

    comparison = {}
    for f in LIFE_FACTORS:
        m, fa = data[f]["mother"], data[f]["father"]
        comparison[f] = {
            "mother": m,
            "father": fa,
            "total": round(m + fa, 3),
            "higher": "Mother" if m > fa else "Father",
            "difference": round(abs(m - fa), 3),
        }

    return {
        "valid": valid,
        "grand_total": grand_total,
        "mother_total": mother_total,
        "father_total": father_total,
        "mother_highest": max(mothers, key=mothers.get),
        "mother_highest_val": max(mothers.values()),
        "mother_lowest": min(mothers, key=mothers.get),
        "mother_lowest_val": min(mothers.values()),
        "father_highest": max(fathers, key=fathers.get),
        "father_highest_val": max(fathers.values()),
        "father_lowest": min(fathers, key=fathers.get),
        "father_lowest_val": min(fathers.values()),
        "comparison": comparison,
    }


# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "Parental Legacy API is running. Visit /docs for Swagger UI."}


@app.post("/upload")
async def upload_excel(file: UploadFile = File(...)):
    """Accept Excel upload and parse baseline data."""
    global uploaded_data
    if not file.filename.endswith((".xlsx", ".xls")):
        raise HTTPException(400, "Only .xlsx / .xls files accepted.")

    content = await file.read()
    try:
        parsed = parse_excel(content)
    except Exception as e:
        raise HTTPException(422, f"Failed to parse Excel: {e}")

    if not parsed:
        raise HTTPException(422, "No valid life factors found in the file.")

    uploaded_data = parsed
    return {
        "status": "success",
        "message": f"Parsed {len(parsed)} life factors from '{file.filename}'.",
        "factors_found": list(parsed.keys()),
    }


@app.get("/analyze")
def analyze():
    """Validate baseline data and return structured comparison."""
    payload = get_analysis_payload(uploaded_data)
    return JSONResponse(content={
        "status": "success",
        **payload,
    })


class GenerateRequest(BaseModel):
    birthDate: str  # "YYYY-MM-DD"


@app.post("/generate")
def generate(req: GenerateRequest):
    """Dynamically generate factor values based on birth date."""
    global generated_data, last_birth_date

    try:
        datetime.strptime(req.birthDate, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(400, "birthDate must be in YYYY-MM-DD format.")

    generated_data = build_generated_data(req.birthDate)
    last_birth_date = req.birthDate

    return JSONResponse(content={"status": "success", **generated_data})


@app.get("/visualize")
def visualize():
    """Return base64 bar and pie chart images."""
    data = generated_data["factors"] if generated_data else {
        f: {"mother": uploaded_data[f]["mother"], "father": uploaded_data[f]["father"]}
        for f in LIFE_FACTORS if f in uploaded_data
    }

    m_total = round(sum(data[f]["mother"] for f in LIFE_FACTORS if f in data), 3)
    f_total = round(sum(data[f]["father"] for f in LIFE_FACTORS if f in data), 3)

    title = (f"Mother vs Father – {last_birth_date}" if last_birth_date
             else "Mother vs Father – Baseline Data")

    bar = make_bar_chart(data, title)
    pie = make_pie_chart(m_total, f_total)

    return JSONResponse(content={
        "status": "success",
        "bar_chart_base64": bar,
        "pie_chart_base64": pie,
        "note": "Decode base64 strings to display PNG images.",
    })


@app.get("/report")
def report():
    """Generate and download a full PDF report."""
    analysis = get_analysis_payload(uploaded_data)

    data_for_chart = generated_data["factors"] if generated_data else {
        f: {"mother": uploaded_data[f]["mother"], "father": uploaded_data[f]["father"]}
        for f in LIFE_FACTORS if f in uploaded_data
    }
    m_total = round(sum(data_for_chart[f]["mother"] for f in LIFE_FACTORS if f in data_for_chart), 3)
    f_total = round(sum(data_for_chart[f]["father"] for f in LIFE_FACTORS if f in data_for_chart), 3)

    bar = make_bar_chart(data_for_chart)
    pie = make_pie_chart(m_total, f_total)
    pdf_bytes = make_pdf_report(analysis, generated_data, bar, pie)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"parental_legacy_report_{timestamp}.pdf"

    # return StreamingResponse(
    #     io.BytesIO(pdf_bytes),
    #     media_type="application/pdf",
    #     headers={"Content-Disposition": "attachment; filename=parental_legacy_report.pdf"},
    # )
    return StreamingResponse(
    io.BytesIO(pdf_bytes),
    media_type="application/pdf",
    headers={
        "Content-Disposition":
        f'attachment; filename="{filename}"'
    },
)