# Redrob Hackathon — Intelligent Candidate Discovery & Ranking

## Overview

This is a rule-based, multi-signal candidate ranking system for the Redrob Intelligent Candidate Discovery & Ranking Challenge. It ranks 100K candidates against a Senior AI Engineer job description using a hybrid scoring approach that goes beyond keyword matching.

## Quick Start

### Prerequisites
- Python 3.8+
- No external dependencies required (stdlib only)

### Run the Pipeline

```bash
# Single command to produce submission.csv from candidates.jsonl
python rank.py --candidates ./candidates.jsonl --out ./submission.csv
```

### Validate Output

```bash
python validate_submission.py submission.csv
```

## Architecture

### Scoring Pipeline

The system uses a **6-component weighted scorer** that processes each candidate through feature extraction and multi-signal scoring:

```
candidates.jsonl → Feature Extraction → Scoring → Ranking → CSV Output
                        │                  │
                        ▼                  ▼
                  23 behavioral      6 weighted components:
                  signals from       • Title/Role match (25%)
                  Redrob platform    • Skills match (25%)
                                     • Experience fit (15%)
                                     • Career quality (15%)
                                     • Behavioral signals (15%)
                                     • Location/logistics (5%)
```

### What Makes It Different from Keyword Matching

1. **Title-first filtering**: A "Marketing Manager" with all the AI keywords still scores near zero because the JD explicitly says keyword stuffers aren't a fit. The system checks if the candidate's actual career trajectory demonstrates AI/ML work, not just skill listings.

2. **Career trajectory analysis**: Each candidate's career history is parsed to detect:
   - AI/ML relevant roles (by description analysis, not just title)
   - Production vs research experience
   - Product company vs consulting-only career
   - Job-hopping patterns (avg tenure < 18 months)

3. **Honeypot detection**: Candidates with impossible profiles (expert in 10+ skills with 0 months usage, experience duration impossibilities) are automatically flagged and heavily penalized.

4. **Behavioral signal multipliers**: A perfect-on-paper candidate who hasn't logged in for 6 months and has a 5% recruiter response rate is down-weighted. Active, responsive candidates are boosted.

5. **Specific reasoning**: Each candidate gets a 1-2 sentence justification referencing their actual profile facts, not templated text.

### Module Structure

```
├── rank.py                  # Main pipeline entry point
├── src/
│   ├── jd_parser.py         # Structured JD requirements
│   ├── candidate_features.py # Feature extraction from candidate JSON
│   ├── scorer.py            # Multi-signal scoring engine
│   ├── reasoning.py         # Per-candidate reasoning generation
│   └── output_writer.py     # Submission CSV writer
├── requirements.txt         # Dependencies (stdlib only for ranking)
├── submission_metadata.yaml # Submission metadata
└── deck/
    └── DECK.md             # Presentation deck
```

### Scoring Methodology

| Component | Weight | What It Measures |
|-----------|--------|-----------------|
| Title/Role | 25% | Current title alignment with Senior AI Engineer (strong AI titles → 1.0, non-tech → 0.02) |
| Skills | 25% | Coverage of critical JD skills (embeddings, vector DB, NLP, ranking), proficiency depth, trust signals |
| Experience | 15% | Years of experience fit (5-9yr sweet spot), penalizes too junior or too senior |
| Career Quality | 15% | AI-relevant roles, production deployment, product companies, tenure stability, education tier |
| Behavioral | 15% | Recency, recruiter response rate, GitHub activity, profile completeness, verification |
| Location | 5% | India-based (preferred locations: Pune, Noida, Hyderabad, Bangalore), relocation willingness |

### Performance

- **Runtime**: ~60-90 seconds for 100K candidates on CPU
- **Memory**: < 4 GB peak
- **Dependencies**: Python stdlib only (no GPU, no network, no external APIs)

## Design Decisions

1. **Rule-based over embedding-based**: The compute constraint (5 min, CPU only, no network) rules out real-time LLM calls and makes large model inference impractical. A carefully designed rule-based scorer with explicit domain knowledge outperforms generic embeddings on this specific JD.

2. **Hardcoded JD parsing**: Since there's a single fixed JD, we encode it as structured data rather than NLP-parsing it at runtime. This gives precision, speed, and auditability.

3. **Honeypot-aware**: The dataset explicitly contains ~80 honeypot candidates. Our system detects them through impossibility checks (expert skills with 0 duration, career duration mismatches) rather than special-casing.

4. **Reasoning from scoring components**: Reasoning is generated from the same features used for scoring, ensuring consistency and preventing hallucination.

## What We'd Improve With More Time

- **Semantic matching via pre-computed embeddings**: Pre-compute sentence embeddings for all candidate summaries/descriptions using a local model (all-MiniLM-L6-v2), then use cosine similarity as an additional scoring component
- **Learning-to-rank**: If ground truth data were available, train a LightGBM/XGBoost model on the feature vectors
- **Career description NLP**: Deeper parsing of role descriptions using keyword extraction or NER
- **Salary/compensation alignment**: Factor in salary expectations vs market rates for the role
- **Skill assessment scores**: Weight Redrob platform assessment scores more heavily for critical skills

## License

Built for the Redrob Hackathon 2026.
