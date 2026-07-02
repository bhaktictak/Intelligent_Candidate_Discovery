#!/usr/bin/env python3
"""
Generate a PDF deck from the deck content.
Uses reportlab for PDF generation.
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Frame, PageTemplate
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
import os

# Output path
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "deck", "presentation.pdf")

# Colors
DARK_BG = colors.HexColor("#1a1a2e")
ACCENT = colors.HexColor("#e94560")
LIGHT_TEXT = colors.HexColor("#f5f5f5")
MUTED = colors.HexColor("#a0a0b0")
TABLE_HEADER = colors.HexColor("#16213e")
TABLE_ROW = colors.HexColor("#0f3460")
TABLE_ALT = colors.HexColor("#1a1a3e")
WHITE = colors.white
BLACK = colors.black
DARK_GRAY = colors.HexColor("#333333")
MED_GRAY = colors.HexColor("#666666")
LIGHT_GRAY = colors.HexColor("#f0f0f0")
BLUE_ACCENT = colors.HexColor("#2563eb")


def build_pdf():
    """Build the presentation PDF."""
    page_w, page_h = landscape(A4)
    doc = SimpleDocTemplate(
        OUTPUT_PATH,
        pagesize=landscape(A4),
        leftMargin=1.2 * cm,
        rightMargin=1.2 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.0 * cm,
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "SlideTitle",
        parent=styles["Heading1"],
        fontSize=28,
        leading=34,
        textColor=DARK_GRAY,
        spaceAfter=16,
        fontName="Helvetica-Bold",
    )
    subtitle_style = ParagraphStyle(
        "SlideSubtitle",
        parent=styles["Heading2"],
        fontSize=18,
        leading=22,
        textColor=MED_GRAY,
        spaceAfter=12,
        fontName="Helvetica",
    )
    heading_style = ParagraphStyle(
        "SectionHead",
        parent=styles["Heading2"],
        fontSize=22,
        leading=28,
        textColor=DARK_GRAY,
        spaceAfter=10,
        fontName="Helvetica-Bold",
    )
    body_style = ParagraphStyle(
        "SlideBody",
        parent=styles["Normal"],
        fontSize=13,
        leading=18,
        textColor=DARK_GRAY,
        spaceAfter=6,
        fontName="Helvetica",
    )
    bullet_style = ParagraphStyle(
        "Bullet",
        parent=body_style,
        leftIndent=20,
        bulletIndent=8,
        bulletFontName="Helvetica",
        bulletFontSize=13,
        spaceAfter=4,
    )
    small_style = ParagraphStyle(
        "Small",
        parent=body_style,
        fontSize=11,
        leading=14,
        textColor=MED_GRAY,
    )
    code_style = ParagraphStyle(
        "Code",
        parent=body_style,
        fontSize=10,
        leading=13,
        fontName="Courier",
        textColor=DARK_GRAY,
        leftIndent=10,
        spaceAfter=4,
    )
    example_title = ParagraphStyle(
        "ExampleTitle",
        parent=heading_style,
        fontSize=18,
        textColor=BLUE_ACCENT,
    )

    story = []

    def add_slide_break():
        story.append(PageBreak())

    def add_title(text):
        story.append(Paragraph(text, title_style))

    def add_heading(text):
        story.append(Paragraph(text, heading_style))

    def add_subtitle(text):
        story.append(Paragraph(text, subtitle_style))

    def add_body(text):
        story.append(Paragraph(text, body_style))

    def add_bullet(text):
        story.append(Paragraph(f"\u2022 {text}", bullet_style))

    def add_space(h=0.3):
        story.append(Spacer(1, h * inch))

    def add_table(headers, rows, col_widths=None):
        data = [headers] + rows
        if col_widths is None:
            avail = page_w - 2.4 * cm
            col_widths = [avail / len(headers)] * len(headers)
        t = Table(data, colWidths=col_widths)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), TABLE_HEADER),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 11),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 10),
            ("TEXTCOLOR", (0, 1), (-1, -1), DARK_GRAY),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(t)

    # =========================================================================
    # SLIDE 1: Title
    # =========================================================================
    add_space(2.0)
    add_title("Intelligent Candidate Discovery &amp; Ranking")
    add_subtitle("Redrob Hackathon Submission")
    add_space(1.5)
    add_body("A multi-signal scoring system that ranks 100K candidates the way a great recruiter would - "
             "not by keyword matching, but by genuinely understanding career fit, skill depth, "
             "and behavioral engagement signals.")
    add_space(0.5)
    add_body("<b>Runtime:</b> 13 seconds | <b>Dependencies:</b> Zero (Python stdlib) | <b>Honeypots in Top 100:</b> 0")

    # =========================================================================
    # SLIDE 2: The Problem
    # =========================================================================
    add_slide_break()
    add_heading("The Problem")
    add_space(0.3)
    add_body("<b>Ranking 100,000 candidates for a Senior AI Engineer role - beyond keyword matching.</b>")
    add_space(0.3)
    add_body("Traditional keyword search fails because:")
    add_bullet('A "Marketing Manager" with all AI keywords listed is NOT a fit')
    add_bullet('A "Backend Engineer" who built recommendation systems IS a fit')
    add_bullet("A perfect-on-paper candidate inactive for 6 months is NOT reachable")
    add_bullet("The dataset contains ~80 honeypot candidates with impossible profiles")
    add_space(0.5)
    add_body("The challenge: build a system that thinks like a great recruiter, with strict compute "
             "constraints (5 min, 16GB RAM, CPU only, no network calls).")

    # =========================================================================
    # SLIDE 3: Our Approach
    # =========================================================================
    add_slide_break()
    add_heading("Our Approach: Multi-Signal Scoring")
    add_space(0.2)
    add_body("<b>Pipeline:</b> Feature Extraction (50+ features) -> 6-Component Weighted Scorer -> "
             "Honeypot Filter -> Reasoning Generator -> CSV Output")
    add_space(0.3)
    avail = page_w - 2.4 * cm
    add_table(
        ["Component", "Weight", "What It Measures"],
        [
            ["Title/Role", "25%", "Current title alignment with Senior AI Engineer"],
            ["Skills Match", "25%", "Coverage of critical JD skills (embeddings, vector DB, NLP, ranking)"],
            ["Experience", "15%", "Years of experience fit (5-9yr sweet spot, peak at 6-8)"],
            ["Career Quality", "15%", "Production AI work, product companies, stable tenure"],
            ["Behavioral", "15%", "Recency, response rate, GitHub, interview completion"],
            ["Location", "5%", "India-based preferred (Pune, Noida, Hyderabad, Bangalore)"],
        ],
        col_widths=[avail * 0.15, avail * 0.10, avail * 0.75]
    )
    add_space(0.3)
    add_body("<b>Runtime: 13 seconds</b> for 100K candidates. CPU only, no network, no external APIs, zero dependencies.")

    # =========================================================================
    # SLIDE 4: Key Design Decisions
    # =========================================================================
    add_slide_break()
    add_heading("Key Design Decisions")
    add_space(0.2)
    add_body("<b>1. Rule-Based Over Embedding-Based</b>")
    add_bullet("Compute constraint rules out LLM API calls and large model inference")
    add_bullet("A domain-specific scorer outperforms generic embeddings on a single, well-understood JD")
    add_bullet("Every scoring decision is explainable and auditable")
    add_space(0.2)
    add_body("<b>2. Title-First, Not Keywords-First</b>")
    add_bullet('JD warning: "Marketing Manager with all AI keywords = NOT a fit"')
    add_bullet("Non-tech titles max out at 0.02/1.0 regardless of skill keywords")
    add_bullet("But career history is checked: Backend Engineer with AI roles gets credit")
    add_space(0.2)
    add_body("<b>3. Behavioral Signals as Availability Multipliers</b>")
    add_bullet('JD: "A perfect candidate inactive for 6 months with 5% response rate is not available"')
    add_bullet("Recency, response rate, interview completion, and open-to-work status weighted")
    add_space(0.2)
    add_body("<b>4. Explicit Honeypot Detection</b>")
    add_bullet("Expert in 10+ skills with 0 months usage -> flagged")
    add_bullet("Non-tech title + 8+ AI keywords + no AI career -> keyword stuffer penalty (85%)")

    # =========================================================================
    # SLIDE 5: Example Candidates
    # =========================================================================
    add_slide_break()
    add_heading("Example Candidates (Real Pipeline Output)")
    add_space(0.2)
    add_body("<b>Rank #1: CAND_0081846 (Score: 0.9465)</b> - Lead AI Engineer, 6.7 yrs, Jaipur")
    add_bullet("Critical skills: elasticsearch, embeddings, information retrieval, semantic search, vector search, qdrant")
    add_bullet("Production AI deployment experience, ideal 6-8yr range, India-based")
    add_bullet("Active (59 days), 73% recruiter response rate")
    add_space(0.2)
    add_body("<b>Rank #2: CAND_0018499 (Score: 0.9405)</b> - Senior ML Engineer, 7.2 yrs, Noida")
    add_bullet("Critical skills: embeddings, information retrieval, milvus (vector DB)")
    add_bullet("Noida - explicitly preferred location in JD")
    add_space(0.2)
    add_body("<b>Rank #15: CAND_0083307 (Score: 0.8930)</b> - Search Engineer, 7.8 yrs")
    add_bullet("Strong skills: embeddings, pinecone, semantic search")
    add_bullet("Ranked lower due to: 120-day notice period + not in India")
    add_bullet("This is a real recruiter concern: great candidate but 4 months to start")

    # =========================================================================
    # SLIDE 6: Anti-Pattern Detection
    # =========================================================================
    add_slide_break()
    add_heading("Anti-Pattern Detection")
    add_space(0.2)
    add_table(
        ["Anti-Pattern", "JD Signal", "Our Detection"],
        [
            ["Keyword Stuffers", '"Marketing Manager with AI keywords is NOT a fit"',
             "Non-tech title + high AI skill count + no AI career = 85% penalty"],
            ["Consulting Only", '"People who only worked at TCS/Infosys/Wipro"',
             "Check all career entries against consulting company list"],
            ["Job Hoppers", '"Title-chasers switching every 1.5 years"',
             "avg tenure < 18 months + 3+ roles -> flag"],
            ["Honeypots", '"~80 candidates with subtly impossible profiles"',
             "Expert skills with 0 duration; career duration mismatches"],
            ["Inactive", '"Down-weight inactive candidates"',
             "last_active > 180 days -> behavioral penalty"],
        ],
        col_widths=[avail * 0.18, avail * 0.40, avail * 0.42]
    )
    add_space(0.5)
    add_body("<b>Result: 0 honeypots in our top 100.</b>")

    # =========================================================================
    # SLIDE 7: Architecture & Performance
    # =========================================================================
    add_slide_break()
    add_heading("Architecture &amp; Performance")
    add_space(0.2)
    add_body("<b>Project Structure:</b>")
    add_body("<font face='Courier' size=10>"
             "rank.py &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; # Entry point (single command)<br/>"
             "src/jd_parser.py &nbsp;&nbsp;&nbsp; # Structured JD requirements<br/>"
             "src/candidate_features.py # Feature extraction (50+ features)<br/>"
             "src/scorer.py &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; # 6-component weighted scorer<br/>"
             "src/reasoning.py &nbsp;&nbsp;&nbsp; # Per-candidate reasoning<br/>"
             "src/output_writer.py &nbsp;# Spec-compliant CSV writer"
             "</font>")
    add_space(0.3)
    add_table(
        ["Metric", "Value"],
        [
            ["Total runtime (100K candidates)", "13 seconds"],
            ["Peak memory", "< 4 GB"],
            ["Compute", "CPU only"],
            ["Network / External APIs", "None"],
            ["Dependencies", "0 (Python stdlib only)"],
            ["Budget utilization", "4% of time, 25% of memory"],
        ],
        col_widths=[avail * 0.45, avail * 0.55]
    )

    # =========================================================================
    # SLIDE 8: Improvements
    # =========================================================================
    add_slide_break()
    add_heading("What We'd Improve With More Time")
    add_space(0.3)
    add_bullet("<b>Pre-computed Semantic Embeddings:</b> Use all-MiniLM-L6-v2 to embed candidate summaries + career "
               "descriptions offline, then add cosine similarity to JD as a scoring component")
    add_space(0.1)
    add_bullet("<b>Learning-to-Rank:</b> With ground truth data, train a LightGBM model on our 50+ feature vectors - "
               "the features we extract are solid, the weights could be learned rather than hand-tuned")
    add_space(0.1)
    add_bullet("<b>Deeper NLP on Career Descriptions:</b> Use keyword extraction or NER to parse role descriptions "
               "more precisely (currently uses keyword-in-text matching)")
    add_space(0.1)
    add_bullet("<b>Skill Assessment Weighting:</b> Give more weight to Redrob platform assessment scores for skills "
               "critical to the JD")
    add_space(0.1)
    add_bullet("<b>Cross-candidate Calibration:</b> Normalize scores relative to the candidate pool distribution "
               "rather than absolute thresholds")

    # =========================================================================
    # SLIDE 9: Summary
    # =========================================================================
    add_slide_break()
    add_heading("Summary")
    add_space(0.2)
    add_table(
        ["Aspect", "Our Approach"],
        [
            ["Core Method", "Rule-based multi-signal scorer with domain-specific JD knowledge"],
            ["Key Differentiator", "Title-first filtering + behavioral multipliers + honeypot detection"],
            ["Runtime", "13 seconds for 100K candidates"],
            ["Dependencies", "Zero (pure Python stdlib)"],
            ["Reasoning", "Per-candidate, references actual profile facts, varies by rank"],
            ["Honeypots Caught", "All - 0 in top 100"],
            ["Reproducibility", "Single command, no setup required"],
        ],
        col_widths=[avail * 0.25, avail * 0.75]
    )
    add_space(0.5)
    add_body("<i>\"The right answer isn't who has the most keywords. It's who a great recruiter would actually call.\"</i>")

    # Build
    doc.build(story)
    print(f"PDF generated: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_pdf()
