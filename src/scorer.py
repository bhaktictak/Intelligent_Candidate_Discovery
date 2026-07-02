"""
Candidate Scorer — multi-signal scoring engine.

Computes a composite score for each candidate using weighted components:
  1. Title/Role relevance (25%)
  2. Skills match (25%)
  3. Experience fit (15%)
  4. Career quality (15%)
  5. Behavioral signals (15%)
  6. Location/logistics (5%)

Honeypot candidates are penalized to score near zero.
"""

import logging
import math

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Component weights — these sum to 1.0
# ---------------------------------------------------------------------------
WEIGHTS = {
    "title_role":       0.25,
    "skills":           0.25,
    "experience":       0.15,
    "career_quality":   0.15,
    "behavioral":       0.15,
    "location":         0.05,
}


def _clamp(value, lo=0.0, hi=1.0):
    """Clamp a value between lo and hi."""
    return max(lo, min(hi, value))


def score_title_role(f: dict) -> float:
    """
    Score based on current title and headline relevance.
    AI/ML titles score highest; non-tech titles score near zero.
    """
    title = f["current_title_lower"]
    headline = f.get("headline", "").lower()
    combined = f"{title} {headline}"

    # Strong AI/ML titles
    strong_keywords = [
        "ai engineer", "ml engineer", "machine learning",
        "data scientist", "nlp engineer", "search engineer",
        "ranking engineer", "recommendation", "applied scientist",
        "research engineer", "retrieval",
    ]
    if any(kw in combined for kw in strong_keywords):
        return 1.0

    # Moderate: engineering roles that could be adjacent
    moderate_keywords = [
        "data engineer", "backend engineer", "software engineer",
        "full stack", "python developer", "tech lead",
        "platform engineer", "devops", "cloud engineer",
    ]
    if any(kw in combined for kw in moderate_keywords):
        # Boost if headline/summary mentions AI
        ai_in_profile = any(
            kw in combined for kw in ["ai", "ml", "machine learning", "nlp", "ranking"]
        )
        return 0.65 if ai_in_profile else 0.45

    # Weak: tangentially technical
    weak_keywords = [
        "frontend", "mobile developer", ".net", "java developer",
        "qa engineer", "test engineer",
    ]
    if any(kw in combined for kw in weak_keywords):
        return 0.15

    # Non-tech titles
    non_tech = [
        "hr manager", "marketing manager", "sales", "accountant",
        "operations manager", "customer support", "graphic designer",
        "content writer", "mechanical engineer", "civil engineer",
        "project manager", "business analyst",
    ]
    if any(kw in title for kw in non_tech):
        # Even with AI skills, a non-tech title is a red flag
        # But check career history — maybe they transitioned
        if f.get("ai_relevant_roles", 0) >= 2:
            return 0.20  # Some credit for career history
        return 0.02

    # Unknown/other title — score based on signals
    if f.get("is_ai_ml_title"):
        return 0.75
    if f.get("is_engineering_title"):
        return 0.40
    return 0.10


def score_skills(f: dict) -> float:
    """
    Score based on AI/ML skill coverage, proficiency, and trust signals.

    Rewards:
    - Coverage of critical JD skills (embeddings, vector DB, NLP, ranking)
    - Python proficiency
    - Skill duration (not just listing)
    - Endorsements

    Penalizes:
    - Expert claims with zero usage duration (honeypot signal)
    - Skills without endorsements or assessment scores
    """
    ai_critical = f.get("ai_critical_count", 0)
    ai_broader = f.get("ai_skills_count", 0)
    has_python = f.get("has_python", False)
    avg_duration = f.get("avg_skill_duration_months", 0)
    expert_zero = f.get("expert_zero_duration_count", 0)
    total_skills = f.get("total_skills", 0)

    # Base: critical skill coverage (out of ~15 possible)
    critical_score = min(ai_critical / 5.0, 1.0)  # 5 critical skills = full marks

    # Broader AI skill coverage bonus
    broader_bonus = min(ai_broader / 10.0, 1.0) * 0.2

    # Python is a must
    python_bonus = 0.10 if has_python else 0.0

    # Skill depth: average duration
    if avg_duration >= 36:
        depth_bonus = 0.15
    elif avg_duration >= 24:
        depth_bonus = 0.10
    elif avg_duration >= 12:
        depth_bonus = 0.05
    else:
        depth_bonus = 0.0

    # Trust penalty: expert skills with 0 duration
    trust_penalty = min(expert_zero * 0.08, 0.30)

    # Assessment scores from Redrob platform
    assessments = f.get("skill_assessments", {})
    ai_assessment_skills = set()
    assessment_bonus = 0.0
    if assessments:
        for skill_name, score_val in assessments.items():
            if skill_name.lower() in (
                "python", "machine learning", "nlp", "deep learning",
                "data science", "sql", "statistics",
            ):
                ai_assessment_skills.add(skill_name.lower())
                if score_val >= 80:
                    assessment_bonus += 0.03
                elif score_val >= 60:
                    assessment_bonus += 0.01
        assessment_bonus = min(assessment_bonus, 0.15)

    raw = critical_score * 0.55 + broader_bonus + python_bonus + depth_bonus + assessment_bonus - trust_penalty
    return _clamp(raw)


def score_experience(f: dict) -> float:
    """
    Score based on years of experience matching the JD sweet spot (5-9 years).
    """
    yoe = f.get("years_of_experience", 0)

    # Ideal: 5-9 years
    if 5 <= yoe <= 9:
        # Peak at 6-8
        if 6 <= yoe <= 8:
            return 1.0
        return 0.85

    # Close: 4-5 or 9-12
    if 4 <= yoe < 5:
        return 0.65
    if 9 < yoe <= 12:
        return 0.70

    # Acceptable: 3-4 or 12-15
    if 3 <= yoe < 4:
        return 0.35
    if 12 < yoe <= 15:
        return 0.50

    # Too junior or too senior
    if yoe < 3:
        return 0.10
    if yoe > 15:
        return 0.30

    return 0.20


def score_career_quality(f: dict) -> float:
    """
    Score based on career trajectory, company quality, and domain relevance.

    Rewards:
    - AI/ML relevant roles in career history
    - Production AI work
    - Product company experience
    - Stable tenure

    Penalizes:
    - Consulting-only career (JD explicitly says no)
    - Job-hopping (< 1.5 year average tenure)
    - No production experience
    """
    score = 0.0

    # AI-relevant roles (out of total)
    ai_roles = f.get("ai_relevant_roles", 0)
    if ai_roles >= 3:
        score += 0.30
    elif ai_roles >= 2:
        score += 0.25
    elif ai_roles >= 1:
        score += 0.15
    else:
        score += 0.0

    # Production AI work
    if f.get("has_production_ai"):
        score += 0.25
    elif ai_roles > 0:
        score += 0.10  # AI work but maybe not production

    # Product company vs consulting
    if f.get("consulting_only_career"):
        score -= 0.15  # JD explicitly penalizes consulting-only
    elif f.get("product_company_roles", 0) >= 2:
        score += 0.15
    elif f.get("product_company_roles", 0) >= 1:
        score += 0.08

    # Tenure stability
    if f.get("is_job_hopper"):
        score -= 0.10
    elif f.get("avg_tenure_months", 0) >= 24:
        score += 0.10  # Good stability
    elif f.get("avg_tenure_months", 0) >= 18:
        score += 0.05

    # Education bonus (small)
    tier = f.get("best_edu_tier", "unknown")
    if tier == "tier_1":
        score += 0.10
    elif tier == "tier_2":
        score += 0.05

    if f.get("has_cs_degree"):
        score += 0.05

    return _clamp(score)


def score_behavioral(f: dict) -> float:
    """
    Score based on Redrob behavioral signals.
    These signals indicate whether the candidate is actually reachable and engaged.
    """
    score = 0.0

    # Recency of activity (most important behavioral signal)
    days_since_active = f.get("days_since_active", 365)
    if days_since_active <= 7:
        score += 0.25
    elif days_since_active <= 30:
        score += 0.20
    elif days_since_active <= 90:
        score += 0.12
    elif days_since_active <= 180:
        score += 0.05
    else:
        score -= 0.05  # Inactive for 6+ months — JD says down-weight

    # Recruiter response rate
    response_rate = f.get("recruiter_response_rate", 0)
    if response_rate >= 0.7:
        score += 0.20
    elif response_rate >= 0.4:
        score += 0.12
    elif response_rate >= 0.2:
        score += 0.05
    else:
        score -= 0.05  # Very low response rate

    # Open to work
    if f.get("open_to_work"):
        score += 0.10

    # Interview completion rate
    icr = f.get("interview_completion_rate", 0)
    if icr >= 0.8:
        score += 0.10
    elif icr >= 0.5:
        score += 0.05

    # Profile completeness
    completeness = f.get("profile_completeness", 0)
    if completeness >= 80:
        score += 0.08
    elif completeness >= 60:
        score += 0.04

    # GitHub activity (relevant for AI engineer role)
    github = f.get("github_activity_score", -1)
    if github >= 60:
        score += 0.08
    elif github >= 30:
        score += 0.04
    elif github == -1:
        pass  # No GitHub linked — neutral

    # Verification signals
    if f.get("verified_email"):
        score += 0.02
    if f.get("verified_phone"):
        score += 0.02
    if f.get("linkedin_connected"):
        score += 0.03

    # Saved by recruiters (social proof)
    saved = f.get("saved_by_recruiters_30d", 0)
    if saved >= 5:
        score += 0.05
    elif saved >= 2:
        score += 0.02

    # Notice period
    notice = f.get("notice_period_days", 90)
    if notice <= 30:
        score += 0.05
    elif notice <= 60:
        score += 0.02
    elif notice > 90:
        score -= 0.03

    return _clamp(score)


def score_location(f: dict) -> float:
    """Score based on location fit."""
    if f.get("is_preferred_location"):
        return 1.0
    if f.get("is_in_india"):
        if f.get("willing_to_relocate"):
            return 0.80
        return 0.60
    # International
    if f.get("willing_to_relocate"):
        return 0.30
    return 0.15


def compute_composite_score(f: dict) -> dict:
    """
    Compute the final composite score and per-component scores.

    Returns a dict with:
      - 'composite': float (0-1)
      - 'components': dict of component_name -> score
      - 'honeypot_penalty': bool
    """
    # Compute each component
    components = {
        "title_role":     score_title_role(f),
        "skills":         score_skills(f),
        "experience":     score_experience(f),
        "career_quality": score_career_quality(f),
        "behavioral":     score_behavioral(f),
        "location":       score_location(f),
    }

    # Weighted sum
    composite = sum(
        components[k] * WEIGHTS[k]
        for k in WEIGHTS
    )

    # Honeypot penalty
    honeypot_penalty = False
    if f.get("is_likely_honeypot"):
        composite *= 0.05  # Crush honeypot scores
        honeypot_penalty = True
    elif f.get("honeypot_flags", 0) >= 2:
        composite *= 0.3  # Strong suspicion
        honeypot_penalty = True

    # Non-tech title with many AI keywords is suspicious (keyword stuffer)
    if f.get("is_non_tech_title") and f.get("ai_skills_count", 0) >= 8:
        if not f.get("ai_relevant_roles"):
            composite *= 0.15  # Severe penalty for keyword stuffers
            honeypot_penalty = True

    composite = _clamp(composite)

    return {
        "composite": composite,
        "components": components,
        "honeypot_penalty": honeypot_penalty,
    }
