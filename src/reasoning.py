"""
Reasoning Generator — produces specific, honest, per-candidate reasoning
strings that reference actual profile facts.

The reasoning must:
- Reference specific facts (title, years, skills, company, signals)
- Connect to JD requirements
- Acknowledge gaps honestly
- Vary across candidates (not templated)
- Match the rank's tone
"""


def generate_reasoning(f: dict, score_result: dict, rank: int) -> str:
    """
    Generate a 1-2 sentence reasoning for why this candidate is at this rank.

    f: extracted features dict
    score_result: dict with 'composite', 'components', 'honeypot_penalty'
    rank: the assigned rank (1 = best)
    """
    parts = []
    components = score_result["components"]
    title = f["current_title"]
    yoe = f["years_of_experience"]
    location = f["location"]
    company = f.get("current_company", "")

    # --- Strengths ---
    strengths = []
    concerns = []

    # Title relevance
    if components["title_role"] >= 0.8:
        strengths.append(f"{title} with {yoe:.1f} years experience")
    elif components["title_role"] >= 0.45:
        strengths.append(f"{title} ({yoe:.1f} yrs) — adjacent engineering role")
    else:
        concerns.append(f"current role is {title} (non-core AI/ML)")

    # Skills
    critical_skills = f.get("ai_critical_matched", set())
    ai_count = f.get("ai_skills_count", 0)
    if critical_skills:
        # Pick top 3 most relevant to mention
        display_skills = sorted(critical_skills)[:3]
        strengths.append(f"has critical skills: {', '.join(display_skills)}")
    elif ai_count >= 3:
        strengths.append(f"{ai_count} AI-relevant skills")
    elif ai_count == 0:
        concerns.append("no AI/ML skills listed")

    if f.get("has_python"):
        pass  # Don't clutter reasoning with Python unless it's all they have
    elif ai_count == 0:
        concerns.append("no Python listed")

    # Production AI
    if f.get("has_production_ai"):
        strengths.append("production AI/ML deployment experience")
    elif f.get("ai_relevant_roles", 0) > 0:
        strengths.append(f"{f['ai_relevant_roles']} AI-relevant role(s) in career")

    # Career
    if f.get("consulting_only_career"):
        concerns.append("consulting-only career (JD disqualifier)")
    if f.get("is_job_hopper"):
        concerns.append(f"short avg tenure ({f['avg_tenure_months']:.0f} months)")

    # Experience fit
    if 5 <= yoe <= 9:
        pass  # In range, don't mention
    elif yoe < 4:
        concerns.append(f"only {yoe:.1f} years experience (JD asks 5-9)")
    elif yoe > 12:
        concerns.append(f"{yoe:.1f} years — may be over-senior for this role")

    # Location
    if f.get("is_preferred_location"):
        strengths.append(f"based in {location} (preferred location)")
    elif f.get("is_in_india"):
        strengths.append(f"India-based ({location})")
    else:
        concerns.append(f"located in {location} (outside India)")

    # Behavioral
    days_active = f.get("days_since_active", 365)
    response_rate = f.get("recruiter_response_rate", 0)
    if days_active > 180:
        concerns.append(f"inactive for {days_active} days")
    if response_rate < 0.15:
        concerns.append(f"very low recruiter response rate ({response_rate:.0%})")
    elif response_rate >= 0.7:
        strengths.append(f"high engagement ({response_rate:.0%} response rate)")

    # Notice period
    notice = f.get("notice_period_days", 90)
    if notice <= 30:
        strengths.append(f"{notice}-day notice period")
    elif notice > 90:
        concerns.append(f"{notice}-day notice period")

    # GitHub
    github = f.get("github_activity_score", -1)
    if github >= 60:
        strengths.append(f"strong GitHub activity (score: {github:.0f}/100)")

    # Honeypot
    if score_result.get("honeypot_penalty"):
        concerns.append("profile shows suspicious patterns (possible keyword stuffing or honeypot)")

    # --- Build the reasoning string ---
    # Tone should match rank
    if rank <= 10:
        # Top candidates — emphasize strengths
        reasoning = "; ".join(strengths[:4])
        if concerns:
            reasoning += f". Minor concern: {concerns[0]}"
    elif rank <= 30:
        # Good candidates — balanced
        reasoning = "; ".join(strengths[:3])
        if concerns:
            reasoning += f". Concern: {concerns[0]}"
    elif rank <= 60:
        # Moderate candidates — more balanced
        if strengths:
            reasoning = "; ".join(strengths[:2])
        else:
            reasoning = f"{title} with {yoe:.1f} years"
        if concerns:
            reasoning += ". " + "; ".join(concerns[:2])
    else:
        # Ranks 61-100 — still top-100, so these are good candidates
        if strengths and concerns:
            reasoning = "; ".join(strengths[:2])
            reasoning += ". " + "; ".join(concerns[:2])
        elif strengths:
            reasoning = "; ".join(strengths[:3])
        elif concerns:
            reasoning = "; ".join(concerns[:3])
        else:
            reasoning = (
                f"{title} with {yoe:.1f} years experience; "
                f"ranked {rank}/100 based on overall fit scoring"
            )

    # Ensure reasoning is non-empty and reasonably sized
    if not reasoning.strip():
        reasoning = (
            f"{title} at {company} with {yoe:.1f} years experience. "
            f"Score reflects overall fit assessment against Senior AI Engineer requirements."
        )

    # Cap length to ~250 chars for CSV sanity but keep it substantive
    if len(reasoning) > 300:
        reasoning = reasoning[:297] + "..."

    # Replace non-ASCII characters to prevent encoding issues in CSV
    reasoning = reasoning.replace("\u2014", " - ").replace("\u2013", " - ")
    reasoning = reasoning.replace("\u2018", "'").replace("\u2019", "'")
    reasoning = reasoning.replace("\u201c", '"').replace("\u201d", '"')

    return reasoning.strip()
