"""
Job Description Parser — extracts structured requirements from the JD.

This module encodes the JD's requirements as structured data so the scorer
can compare candidates against them without re-parsing text each time.
"""

# ---------------------------------------------------------------------------
# All JD requirements are hardcoded from careful reading of job_description.docx.
# This is intentional: the JD is a fixed input for this hackathon, and encoding
# it as structured data (rather than NLP-parsing it at runtime) gives us
# precision, speed, and auditability.
# ---------------------------------------------------------------------------

JD_REQUIREMENTS = {
    "title": "Senior AI Engineer",
    "company": "Redrob",
    "seniority_years_range": (5, 9),  # flexible — 4 ok if signals strong
    "seniority_years_ideal": (6, 8),

    # --- Location ---
    "preferred_locations": [
        "pune", "noida", "hyderabad", "mumbai", "delhi", "delhi ncr",
        "gurgaon", "gurugram", "bangalore", "bengaluru", "chennai",
        "kolkata",  # India broadly
    ],
    "preferred_countries": ["india"],
    "notice_period_ideal_days": 30,  # sub-30 is ideal; can buy out up to 30
    "notice_period_max_days": 90,    # 30+ still in scope but bar gets higher

    # --- Must-have skills (production experience) ---
    "must_have_skills": [
        "embeddings", "sentence-transformers", "sentence transformers",
        "openai embeddings", "bge", "e5", "embedding",
        "vector database", "pinecone", "weaviate", "qdrant", "milvus",
        "opensearch", "elasticsearch", "faiss", "vector search",
        "hybrid search", "hybrid retrieval",
        "python",
        "ndcg", "mrr", "map", "ranking evaluation", "a/b testing",
        "information retrieval", "search", "ranking", "retrieval",
        "recommendation", "recommendation system", "recommender",
        "rag", "retrieval augmented generation",
        "nlp", "natural language processing", "text processing",
    ],

    # --- Nice-to-have skills ---
    "nice_to_have_skills": [
        "llm fine-tuning", "lora", "qlora", "peft", "fine-tuning",
        "learning-to-rank", "xgboost", "lightgbm", "lambdamart",
        "hr-tech", "recruiting", "marketplace",
        "distributed systems", "kafka", "spark",
        "open-source", "open source",
        "pytorch", "tensorflow", "transformers", "huggingface",
        "bert", "gpt", "llm", "large language model",
        "machine learning", "ml", "deep learning", "neural network",
        "data science", "scikit-learn", "sklearn",
    ],

    # --- Relevant titles (signal of domain fit) ---
    "strong_fit_titles": [
        "ai engineer", "ml engineer", "machine learning engineer",
        "data scientist", "senior data scientist",
        "nlp engineer", "search engineer", "ranking engineer",
        "recommendation engineer", "recommendations engineer",
        "recommendation systems engineer",
        "applied scientist", "research engineer",
        "senior ai engineer", "senior ml engineer",
        "staff engineer", "principal engineer",
        "ai/ml engineer", "ml/ai engineer",
    ],
    "moderate_fit_titles": [
        "data engineer", "backend engineer", "software engineer",
        "full stack developer", "python developer",
        "devops engineer", "cloud engineer", "platform engineer",
        "tech lead", "engineering manager",
    ],
    "weak_fit_titles": [
        "frontend engineer", "mobile developer", ".net developer",
        "java developer", "qa engineer", "test engineer",
    ],
    "no_fit_titles": [
        "hr manager", "marketing manager", "sales executive",
        "accountant", "operations manager", "customer support",
        "graphic designer", "content writer", "project manager",
        "mechanical engineer", "civil engineer", "electrical engineer",
        "business analyst",  # unless their career shows AI work
    ],

    # --- Anti-patterns (from JD explicitly) ---
    "consulting_only_companies": [
        "tcs", "tata consultancy services", "infosys", "wipro",
        "accenture", "cognizant", "capgemini", "hcl", "hcl technologies",
        "tech mahindra", "mindtree", "mphasis", "hexaware", "l&t infotech",
        "ltimindtree", "persistent systems",
    ],

    # --- Domain relevance ---
    "relevant_domains": [
        "nlp", "information retrieval", "search", "ranking",
        "recommendation", "matching", "embeddings", "rag",
        "text mining", "semantic search",
    ],
    "irrelevant_domains": [
        "computer vision", "cv", "image", "speech", "robotics",
        "autonomous", "self-driving",
    ],

    # --- Work mode ---
    "preferred_work_modes": ["onsite", "hybrid", "flexible"],
}


def get_jd_requirements():
    """Return the structured JD requirements dictionary."""
    return JD_REQUIREMENTS


def get_jd_text_summary():
    """Return a concise text summary of the JD for reasoning generation."""
    return (
        "Senior AI Engineer at Redrob (Pune/Noida). Owns ranking, retrieval, "
        "and matching systems. Requires 5-9 years experience with production "
        "embeddings-based retrieval, vector databases/hybrid search, strong Python, "
        "and ranking evaluation frameworks (NDCG/MRR/MAP). Prefers product-company "
        "background over consulting-only. Located in India. Short notice period preferred. "
        "Explicitly does NOT want: keyword-stuffers, title-chasers who hop every 1.5 years, "
        "pure consulting careers, pure research without production, CV/speech/robotics "
        "specialists without NLP/IR, or recent-only LLM experience."
    )
