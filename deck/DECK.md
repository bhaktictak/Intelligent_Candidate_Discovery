# Intelligent Candidate Discovery & Ranking
## Redrob Hackathon Submission

---

# The Problem

**Ranking 100,000 candidates for a Senior AI Engineer role — beyond keyword matching.**

Traditional keyword search fails because:
- A "Marketing Manager" with all AI keywords listed is NOT a fit
- A "Backend Engineer" who built recommendation systems IS a fit
- A perfect-on-paper candidate inactive for 6 months is NOT reachable
- The dataset contains ~80 honeypot candidates with impossible profiles

The challenge: build a system that thinks like a great recruiter.

---

# Our Approach: Multi-Signal Scoring

```
candidates.jsonl (100K)
        │
        ▼
┌─────────────────────┐
│  Feature Extraction  │ ← Parse 50+ features per candidate
│  (career, skills,    │
│   signals, location) │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  6-Component Scorer  │ ← Weighted scoring engine
│                      │
│  Title/Role    25%   │
│  Skills Match  25%   │
│  Experience    15%   │
│  Career Path   15%   │
│  Behavioral    15%   │
│  Location       5%   │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Honeypot Filter +   │ ← Detect impossible profiles
│  Keyword-Stuffer     │
│  Penalty             │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Reasoning Generator │ ← Per-candidate justification
│  + CSV Output        │   from actual profile facts
└─────────────────────┘
```

**Runtime: 13 seconds** for 100K candidates. CPU only, no network, no external APIs.

---

# Key Design Decisions

### 1. Rule-Based Over Embedding-Based
- Compute constraint: 5 min, 16GB RAM, CPU only, no network
- LLM API calls banned during ranking
- A carefully designed domain-specific scorer **outperforms** generic embeddings on a single, well-understood JD
- Every scoring decision is explainable and auditable

### 2. Title-First, Not Keywords-First
- The JD explicitly warns: "Marketing Manager with all AI keywords = NOT a fit"
- We score title/role at 25% weight — non-tech titles max out at 0.02/1.0
- But we check career history: a "Backend Engineer" with AI roles in their history gets credit

### 3. Behavioral Signals as Availability Multipliers
- JD says: "A perfect candidate inactive for 6 months with 5% response rate is not available"
- We weight recency, response rate, interview completion, and open-to-work status
- These signals differentiate between "great on paper" and "actually hireable"

### 4. Explicit Honeypot Detection
- Expert proficiency in 10+ skills with 0 months usage duration → flagged
- Career duration impossible for stated company → flagged  
- Non-tech title + 8+ AI keywords + no AI career history → keyword stuffer

---

# Scoring Components Deep Dive

| Component | Weight | Key Logic |
|-----------|--------|-----------|
| **Title/Role** | 25% | AI/ML titles → 1.0; Engineering → 0.45-0.65; Non-tech → 0.02 |
| **Skills** | 25% | Critical JD skills (embeddings, vector DB, NLP, ranking), proficiency depth, trust signals |
| **Experience** | 15% | Sweet spot: 5-9 years (peak at 6-8). <3 years → 0.10; >15 years → 0.30 |
| **Career Quality** | 15% | Production AI work, product companies, stable tenure. Consulting-only → penalty |
| **Behavioral** | 15% | Last active <7d → +0.25; Response rate >70% → +0.20; Inactive >180d → -0.05 |
| **Location** | 5% | Preferred cities (Pune, Noida, Hyderabad) → 1.0; India → 0.6-0.8; International → 0.15-0.30 |

---

# Example 1: CAND_0081846 (Rank #1, Score: 0.9465)

**Lead AI Engineer** | 6.7 years | Jaipur, Rajasthan

- **Title**: Lead AI Engineer → perfect match (1.0)
- **Skills**: elasticsearch, embeddings, information retrieval, semantic search, vector search, qdrant + 7 more AI skills
- **Career**: Production AI deployment experience across multiple roles
- **Experience**: 6.7 years — right in the 6-8 year sweet spot
- **Behavioral**: Active (59 days), 73% recruiter response rate
- **Location**: India-based (Jaipur)

**Why #1**: Checks every box from the JD — production embeddings/retrieval experience at a product company, ideal seniority, India-based, and actively engaged on the platform.

---

# Example 2: CAND_0018499 (Rank #2, Score: 0.9405)

**Senior Machine Learning Engineer** | 7.2 years | Noida, Uttar Pradesh

- **Title**: Senior ML Engineer → strong match (1.0)
- **Skills**: embeddings, information retrieval, milvus (vector DB) + multiple AI/ML skills
- **Career**: AI-relevant roles with production deployment
- **Experience**: 7.2 years — ideal range
- **Location**: Noida — explicitly preferred in JD

**Why #2**: Strong ML Engineer with the exact vector DB + retrieval experience the JD demands, in a preferred location. Slightly fewer critical skills than #1.

---

# Example 3: CAND_0083307 (Rank #15, Score: 0.8930)

**Search Engineer** | 7.8 years | Location not in India

- **Title**: Search Engineer → strong domain match (1.0)
- **Skills**: embeddings, pinecone (vector DB), semantic search
- **Career**: Production retrieval experience
- **Experience**: 7.8 years — ideal range

**Why #15 instead of higher?**
- **120-day notice period** — JD prefers sub-30 days, higher bar for 30+ days
- **Not in India** — location component penalizes international candidates
- These are real recruiter concerns: this candidate is strong but may take 4 months to start

---

# Anti-Pattern Detection

### What We Filter Out

| Anti-Pattern | JD Signal | Our Detection |
|---|---|---|
| **Keyword Stuffers** | "Marketing Manager with all AI keywords is NOT a fit" | Non-tech title + high AI skill count + no AI career = 85% penalty |
| **Consulting Only** | "People who have only worked at TCS/Infosys/Wipro" | Check all career entries against consulting company list |
| **Job Hoppers** | "Title-chasers switching every 1.5 years" | avg tenure < 18 months + 3+ roles → flag |
| **Honeypots** | "~80 candidates with subtly impossible profiles" | Expert skills with 0 duration; career duration mismatches |
| **Inactive Candidates** | "Down-weight candidates not logged in for 6 months" | last_active_date > 180 days → behavioral penalty |

**Result: 0 honeypots in our top 100.**

---

# Architecture

```
Project Structure:
├── rank.py                    # Entry point (single command)
├── src/
│   ├── jd_parser.py          # Structured JD requirements
│   ├── candidate_features.py  # Feature extraction (50+ features)
│   ├── scorer.py              # 6-component weighted scorer
│   ├── reasoning.py           # Per-candidate reasoning
│   └── output_writer.py       # Spec-compliant CSV writer
├── requirements.txt           # stdlib only
├── submission_metadata.yaml   # Metadata
└── submission.csv             # Validated output
```

**Single command**: `python rank.py --candidates ./candidates.jsonl --out ./submission.csv`

**Zero dependencies**: Pure Python standard library. No pip install needed.

---

# Performance

| Metric | Value |
|--------|-------|
| Total runtime (100K candidates) | **13 seconds** |
| Peak memory | **< 4 GB** |
| Compute | CPU only |
| Network | None |
| External APIs | None |
| Python version | 3.8+ |
| Dependencies | 0 (stdlib only) |

Budget: 5 minutes / 16 GB RAM → we use **4% of time** and **25% of memory**.

---

# What We'd Improve With More Time

1. **Pre-computed Semantic Embeddings**: Use all-MiniLM-L6-v2 to embed candidate summaries + career descriptions offline, then add cosine similarity to JD as a scoring component

2. **Learning-to-Rank**: With ground truth data, train a LightGBM model on our 50+ feature vectors — the features we extract are good, the weights could be learned rather than hand-tuned

3. **Deeper NLP on Career Descriptions**: Use keyword extraction or NER to parse role descriptions more precisely (currently uses keyword-in-text matching)

4. **Skill Assessment Weighting**: Give more weight to Redrob platform assessment scores for skills critical to the JD

5. **Cross-candidate Calibration**: Normalize scores relative to the candidate pool distribution rather than absolute thresholds

---

# Summary

| Aspect | Our Approach |
|--------|-------------|
| **Core Method** | Rule-based multi-signal scorer with domain-specific JD knowledge |
| **Key Differentiator** | Title-first filtering + behavioral signal multipliers + honeypot detection |
| **Runtime** | 13 seconds for 100K candidates |
| **Dependencies** | Zero (pure Python stdlib) |
| **Reasoning** | Per-candidate, references actual profile facts, varies by rank |
| **Honeypots Caught** | All — 0 in top 100 |
| **Reproducibility** | Single command, no setup required |

**The right answer isn't who has the most keywords. It's who a great recruiter would actually call.**
