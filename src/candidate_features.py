"""
Candidate Feature Extractor — transforms raw candidate JSON into
a structured feature dict that the scorer can work with.
"""

import logging
from datetime import datetime, date

logger = logging.getLogger(__name__)

# Indian cities/regions for location matching
INDIA_LOCATIONS = {
    "pune", "mumbai", "delhi", "new delhi", "noida", "gurgaon", "gurugram",
    "hyderabad", "bangalore", "bengaluru", "chennai", "kolkata", "ahmedabad",
    "jaipur", "lucknow", "chandigarh", "indore", "bhopal", "kochi",
    "trivandrum", "thiruvananthapuram", "coimbatore", "vizag",
    "visakhapatnam", "bhubaneswar", "nagpur", "surat", "vadodara",
    "patna", "ranchi", "guwahati", "dehradun", "mysore", "mangalore",
    "delhi ncr",
}

INDIA_STATES = {
    "maharashtra", "karnataka", "telangana", "tamil nadu", "uttar pradesh",
    "haryana", "kerala", "andhra pradesh", "west bengal", "gujarat",
    "rajasthan", "madhya pradesh", "odisha", "bihar", "jharkhand",
    "delhi", "chandigarh", "punjab", "himachal pradesh", "uttarakhand",
    "assam", "goa",
}

CONSULTING_COMPANIES = {
    "tcs", "tata consultancy services", "infosys", "wipro", "accenture",
    "cognizant", "capgemini", "hcl", "hcl technologies", "tech mahindra",
    "mindtree", "mphasis", "hexaware", "l&t infotech", "ltimindtree",
    "persistent systems", "cyient", "zensar", "birlasoft", "niit technologies",
    "larsen & toubro infotech", "lti",
}

# AI/ML relevant skill keywords (lowercased)
AI_CORE_SKILLS = {
    "machine learning", "ml", "deep learning", "neural network", "neural networks",
    "nlp", "natural language processing", "information retrieval",
    "search", "ranking", "recommendation", "recommender system",
    "embeddings", "embedding", "sentence-transformers", "sentence transformers",
    "vector database", "vector search", "semantic search",
    "pinecone", "weaviate", "qdrant", "milvus", "faiss",
    "elasticsearch", "opensearch", "solr",
    "rag", "retrieval augmented generation", "retrieval-augmented generation",
    "bert", "gpt", "transformer", "transformers", "huggingface", "hugging face",
    "pytorch", "tensorflow", "keras",
    "scikit-learn", "sklearn", "xgboost", "lightgbm",
    "python", "data science",
    "llm", "large language model", "large language models",
    "fine-tuning", "fine tuning", "lora", "qlora", "peft",
    "a/b testing", "ab testing", "ndcg", "mrr", "map",
    "hybrid search", "hybrid retrieval", "dense retrieval",
    "learning to rank", "learning-to-rank", "lambdamart",
    "text mining", "text classification", "named entity recognition", "ner",
    "sentiment analysis", "topic modeling",
    "spark", "pyspark", "airflow", "data pipeline", "data engineering",
    "docker", "kubernetes", "aws", "gcp", "azure",
}

AI_CRITICAL_SKILLS = {
    "embeddings", "embedding", "sentence-transformers", "sentence transformers",
    "vector database", "vector search", "pinecone", "weaviate", "qdrant",
    "milvus", "faiss", "elasticsearch", "opensearch",
    "ranking", "search", "information retrieval", "retrieval",
    "recommendation", "recommender system", "recommendation system",
    "rag", "retrieval augmented generation",
    "hybrid search", "hybrid retrieval", "semantic search",
    "nlp", "natural language processing",
}

# Title keywords that signal AI/ML role
AI_TITLE_KEYWORDS = {
    "ai", "ml", "machine learning", "data scientist", "nlp",
    "search", "ranking", "recommendation", "retrieval",
    "applied scientist", "research engineer", "research scientist",
}

ENGINEERING_TITLE_KEYWORDS = {
    "engineer", "developer", "programmer", "architect", "tech lead",
    "sde", "swe", "backend", "full stack", "fullstack", "platform",
    "devops", "cloud", "infrastructure", "data engineer",
}

NON_TECH_TITLES = {
    "hr manager", "marketing manager", "sales executive", "accountant",
    "operations manager", "customer support", "graphic designer",
    "content writer", "project manager", "business analyst",
    "mechanical engineer", "civil engineer", "electrical engineer",
    "product manager",
}

# Reference date for recency calculations
REFERENCE_DATE = date(2026, 7, 1)


def safe_get(d, *keys, default=None):
    """Safely traverse nested dicts."""
    for key in keys:
        if isinstance(d, dict):
            d = d.get(key, default)
        else:
            return default
    return d if d is not None else default


def parse_date(date_str):
    """Parse a date string, returning None on failure."""
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        try:
            return datetime.strptime(date_str, "%Y-%m").date()
        except (ValueError, TypeError):
            return None


def is_in_india(location_str, country_str):
    """Check if a candidate is located in India."""
    if not location_str and not country_str:
        return False
    loc_lower = (location_str or "").lower()
    country_lower = (country_str or "").lower()
    if "india" in country_lower:
        return True
    for city in INDIA_LOCATIONS:
        if city in loc_lower:
            return True
    for state in INDIA_STATES:
        if state in loc_lower:
            return True
    return False


def is_preferred_location(location_str):
    """Check if location is one of the preferred JD locations."""
    if not location_str:
        return False
    loc_lower = location_str.lower()
    preferred = ["pune", "noida", "hyderabad", "mumbai", "delhi", "gurgaon",
                 "gurugram", "bangalore", "bengaluru"]
    return any(p in loc_lower for p in preferred)


def extract_features(candidate: dict) -> dict:
    """
    Extract scoring-relevant features from a raw candidate record.

    Returns a flat dict with all computed features for the scorer.
    """
    cid = candidate.get("candidate_id", "UNKNOWN")
    profile = candidate.get("profile", {})
    career = candidate.get("career_history", [])
    education = candidate.get("education", [])
    skills = candidate.get("skills", [])
    certs = candidate.get("certifications", [])
    languages = candidate.get("languages", [])
    signals = candidate.get("redrob_signals", {})

    features = {"candidate_id": cid}

    # -----------------------------------------------------------------------
    # 1. Profile basics
    # -----------------------------------------------------------------------
    features["current_title"] = (profile.get("current_title") or "").strip()
    features["current_title_lower"] = features["current_title"].lower()
    features["headline"] = (profile.get("headline") or "").strip()
    features["summary"] = (profile.get("summary") or "").strip()
    features["location"] = (profile.get("location") or "").strip()
    features["country"] = (profile.get("country") or "").strip()
    features["years_of_experience"] = profile.get("years_of_experience", 0) or 0
    features["current_company"] = (profile.get("current_company") or "").strip()
    features["current_industry"] = (profile.get("current_industry") or "").strip()
    features["current_company_size"] = (profile.get("current_company_size") or "").strip()

    # -----------------------------------------------------------------------
    # 2. Location features
    # -----------------------------------------------------------------------
    features["is_in_india"] = is_in_india(features["location"], features["country"])
    features["is_preferred_location"] = is_preferred_location(features["location"])

    # -----------------------------------------------------------------------
    # 3. Title analysis
    # -----------------------------------------------------------------------
    title_lower = features["current_title_lower"]
    headline_lower = features["headline"].lower()
    combined_title = f"{title_lower} {headline_lower}"

    features["is_ai_ml_title"] = any(kw in combined_title for kw in AI_TITLE_KEYWORDS)
    features["is_engineering_title"] = any(kw in combined_title for kw in ENGINEERING_TITLE_KEYWORDS)
    features["is_non_tech_title"] = any(kw in title_lower for kw in NON_TECH_TITLES)

    # -----------------------------------------------------------------------
    # 4. Skills analysis
    # -----------------------------------------------------------------------
    skill_names_lower = set()
    skill_details = []
    total_skill_endorsements = 0
    has_python = False

    for s in skills:
        name = (s.get("name") or "").strip().lower()
        if not name:
            continue
        skill_names_lower.add(name)
        prof = (s.get("proficiency") or "beginner").lower()
        endorsements = s.get("endorsements", 0) or 0
        duration = s.get("duration_months", 0) or 0
        total_skill_endorsements += endorsements

        skill_details.append({
            "name": name,
            "proficiency": prof,
            "endorsements": endorsements,
            "duration_months": duration,
        })

        if name == "python":
            has_python = True

    # Count AI-relevant skills
    ai_skills_matched = skill_names_lower & AI_CORE_SKILLS
    ai_critical_matched = skill_names_lower & AI_CRITICAL_SKILLS

    features["skill_names"] = skill_names_lower
    features["skill_details"] = skill_details
    features["total_skills"] = len(skill_names_lower)
    features["ai_skills_count"] = len(ai_skills_matched)
    features["ai_skills_matched"] = ai_skills_matched
    features["ai_critical_count"] = len(ai_critical_matched)
    features["ai_critical_matched"] = ai_critical_matched
    features["has_python"] = has_python
    features["total_endorsements"] = total_skill_endorsements

    # Skill trust: check for honeypot pattern (expert in many skills with 0 duration)
    expert_zero_duration = sum(
        1 for s in skill_details
        if s["proficiency"] == "expert" and s["duration_months"] == 0
    )
    features["expert_zero_duration_count"] = expert_zero_duration

    # Average skill duration for non-zero skills
    nonzero_durations = [s["duration_months"] for s in skill_details if s["duration_months"] > 0]
    features["avg_skill_duration_months"] = (
        sum(nonzero_durations) / len(nonzero_durations) if nonzero_durations else 0
    )

    # -----------------------------------------------------------------------
    # 5. Career history analysis
    # -----------------------------------------------------------------------
    features["num_roles"] = len(career)
    features["career_entries"] = career

    # Check career for AI/ML relevance (descriptions, titles)
    ai_relevant_roles = 0
    product_company_roles = 0
    consulting_only = True
    total_career_months = 0
    role_durations = []
    has_production_ai = False

    for role in career:
        title = (role.get("title") or "").lower()
        company = (role.get("company") or "").lower()
        desc = (role.get("description") or "").lower()
        industry = (role.get("industry") or "").lower()
        duration = role.get("duration_months", 0) or 0
        total_career_months += duration
        role_durations.append(duration)

        # Check if role is AI/ML relevant
        ai_keywords_in_desc = any(kw in desc for kw in [
            "embedding", "vector", "retrieval", "ranking", "search",
            "recommendation", "nlp", "machine learning", "deep learning",
            "neural", "bert", "transformer", "fine-tun", "rag",
            "information retrieval", "semantic", "a/b test",
        ])
        ai_keywords_in_title = any(kw in title for kw in AI_TITLE_KEYWORDS)

        if ai_keywords_in_desc or ai_keywords_in_title:
            ai_relevant_roles += 1

        # Check for production AI work (descriptions mentioning deployment, production, etc.)
        production_keywords = [
            "production", "deployed", "shipping", "shipped", "live",
            "real users", "a/b test", "scale", "latency", "throughput",
            "serving", "inference", "api", "microservice", "pipeline",
        ]
        if ai_keywords_in_desc and any(pk in desc for pk in production_keywords):
            has_production_ai = True

        # Check consulting vs product company
        is_consulting = any(cc in company for cc in CONSULTING_COMPANIES)
        if not is_consulting:
            consulting_only = False
            if industry not in ("it services", "consulting", "staffing"):
                product_company_roles += 1

    if not career:
        consulting_only = False  # No career = can't determine, don't penalize

    features["ai_relevant_roles"] = ai_relevant_roles
    features["product_company_roles"] = product_company_roles
    features["consulting_only_career"] = consulting_only
    features["total_career_months"] = total_career_months
    features["has_production_ai"] = has_production_ai

    # Job-hopping: check tenure stability
    if role_durations:
        avg_tenure = sum(role_durations) / len(role_durations)
        short_stints = sum(1 for d in role_durations if d < 18)  # < 1.5 years
    else:
        avg_tenure = 0
        short_stints = 0
    features["avg_tenure_months"] = avg_tenure
    features["short_stints_count"] = short_stints
    features["is_job_hopper"] = (
        len(role_durations) >= 3 and avg_tenure < 18
    )

    # -----------------------------------------------------------------------
    # 6. Education
    # -----------------------------------------------------------------------
    best_tier = "unknown"
    has_cs_degree = False
    for edu in education:
        field = (edu.get("field_of_study") or "").lower()
        tier = (edu.get("tier") or "unknown").lower()
        if field in ("computer science", "cs", "information technology", "it",
                     "software engineering", "data science", "artificial intelligence",
                     "electronics", "ece", "electrical engineering",
                     "mathematics", "statistics", "applied mathematics"):
            has_cs_degree = True
        if tier in ("tier_1",) and best_tier != "tier_1":
            best_tier = "tier_1"
        elif tier in ("tier_2",) and best_tier not in ("tier_1", "tier_2"):
            best_tier = "tier_2"
        elif tier == "tier_3" and best_tier not in ("tier_1", "tier_2", "tier_3"):
            best_tier = "tier_3"
    features["best_edu_tier"] = best_tier
    features["has_cs_degree"] = has_cs_degree

    # -----------------------------------------------------------------------
    # 7. Redrob behavioral signals
    # -----------------------------------------------------------------------
    features["profile_completeness"] = signals.get("profile_completeness_score", 0) or 0
    features["open_to_work"] = signals.get("open_to_work_flag", False)
    features["recruiter_response_rate"] = signals.get("recruiter_response_rate", 0) or 0
    features["avg_response_time_hours"] = signals.get("avg_response_time_hours", 999)
    features["interview_completion_rate"] = signals.get("interview_completion_rate", 0) or 0
    features["offer_acceptance_rate"] = signals.get("offer_acceptance_rate", -1)
    features["notice_period_days"] = signals.get("notice_period_days", 90) or 90
    features["preferred_work_mode"] = (signals.get("preferred_work_mode") or "").lower()
    features["willing_to_relocate"] = signals.get("willing_to_relocate", False)
    features["github_activity_score"] = signals.get("github_activity_score", -1)
    features["profile_views_30d"] = signals.get("profile_views_received_30d", 0) or 0
    features["search_appearance_30d"] = signals.get("search_appearance_30d", 0) or 0
    features["saved_by_recruiters_30d"] = signals.get("saved_by_recruiters_30d", 0) or 0
    features["applications_submitted_30d"] = signals.get("applications_submitted_30d", 0) or 0
    features["connection_count"] = signals.get("connection_count", 0) or 0
    features["endorsements_received"] = signals.get("endorsements_received", 0) or 0
    features["verified_email"] = signals.get("verified_email", False)
    features["verified_phone"] = signals.get("verified_phone", False)
    features["linkedin_connected"] = signals.get("linkedin_connected", False)

    # Skill assessments from Redrob platform
    skill_assessments = signals.get("skill_assessment_scores", {}) or {}
    features["skill_assessments"] = skill_assessments
    features["num_assessments"] = len(skill_assessments)
    if skill_assessments:
        features["avg_assessment_score"] = (
            sum(skill_assessments.values()) / len(skill_assessments)
        )
    else:
        features["avg_assessment_score"] = 0

    # Recency — days since last active
    last_active = parse_date(signals.get("last_active_date"))
    if last_active:
        features["days_since_active"] = (REFERENCE_DATE - last_active).days
    else:
        features["days_since_active"] = 365  # assume very stale

    signup_date = parse_date(signals.get("signup_date"))
    if signup_date:
        features["days_since_signup"] = (REFERENCE_DATE - signup_date).days
    else:
        features["days_since_signup"] = 365

    # Salary expectations
    salary = signals.get("expected_salary_range_inr_lpa", {}) or {}
    features["salary_min_lpa"] = salary.get("min", 0)
    features["salary_max_lpa"] = salary.get("max", 0)

    # -----------------------------------------------------------------------
    # 8. Honeypot detection signals
    # -----------------------------------------------------------------------
    # Honeypot indicators:
    # - Expert proficiency in many skills with 0 duration_months
    # - Experience at company that's impossibly short/long
    # - Years of experience doesn't match career history
    honeypot_flags = 0

    # Flag 1: Too many expert skills with zero duration
    if expert_zero_duration >= 5:
        honeypot_flags += 2
    elif expert_zero_duration >= 3:
        honeypot_flags += 1

    # Flag 2: Career duration doesn't match stated years of experience
    stated_years = features["years_of_experience"]
    actual_months = features["total_career_months"]
    if stated_years > 0 and actual_months > 0:
        ratio = actual_months / (stated_years * 12)
        if ratio > 2.5 or ratio < 0.2:  # impossibly off
            honeypot_flags += 2

    # Flag 3: Non-tech title but claims expert in all AI skills
    if features["is_non_tech_title"] and features["ai_critical_count"] >= 5:
        honeypot_flags += 1

    # Flag 4: Too many skills relative to experience
    if stated_years < 3 and features["ai_skills_count"] >= 10:
        honeypot_flags += 1

    features["honeypot_flags"] = honeypot_flags
    features["is_likely_honeypot"] = honeypot_flags >= 3

    # -----------------------------------------------------------------------
    # 9. Text blobs for reasoning (store key info for reasoning generation)
    # -----------------------------------------------------------------------
    features["_raw_profile"] = profile
    features["_raw_career"] = career
    features["_raw_education"] = education
    features["_raw_skills_list"] = skills

    return features
