#!/usr/bin/env python3
"""
rank.py — Main pipeline entry point.

Usage:
    python rank.py --candidates ./candidates.jsonl --out ./submission.csv

Runs the full ranking pipeline:
  1. Load candidates (JSONL or JSON)
  2. Extract features for each candidate
  3. Score each candidate
  4. Sort and select top 100
  5. Generate reasoning
  6. Write submission CSV
"""

import argparse
import json
import logging
import sys
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from src.candidate_features import extract_features
from src.scorer import compute_composite_score
from src.reasoning import generate_reasoning
from src.output_writer import write_submission_csv, sort_candidates_for_output

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def load_candidates(path: str) -> list:
    """
    Load candidates from JSONL or JSON file.
    Handles both formats gracefully.
    """
    path = Path(path)
    candidates = []

    if path.suffix == ".json":
        logger.info(f"Loading JSON file: {path}")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            candidates = data
        else:
            candidates = [data]
    elif path.suffix == ".jsonl":
        logger.info(f"Loading JSONL file: {path}")
        with open(path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    candidates.append(json.loads(line))
                except json.JSONDecodeError as e:
                    logger.warning(f"Skipping malformed line {line_num}: {e}")
    elif path.suffix == ".gz":
        import gzip
        logger.info(f"Loading gzipped JSONL file: {path}")
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    candidates.append(json.loads(line))
                except json.JSONDecodeError as e:
                    logger.warning(f"Skipping malformed line {line_num}: {e}")
    else:
        raise ValueError(f"Unsupported file format: {path.suffix}")

    logger.info(f"Loaded {len(candidates)} candidates")
    return candidates


def run_pipeline(candidates_path: str, output_path: str):
    """Run the full ranking pipeline."""
    pipeline_start = time.time()

    # -----------------------------------------------------------------------
    # Step 1: Load candidates
    # -----------------------------------------------------------------------
    logger.info("=" * 60)
    logger.info("STEP 1: Loading candidates")
    logger.info("=" * 60)
    candidates = load_candidates(candidates_path)
    logger.info(f"Loaded {len(candidates)} candidates in {time.time() - pipeline_start:.1f}s")

    # -----------------------------------------------------------------------
    # Step 2: Extract features
    # -----------------------------------------------------------------------
    logger.info("=" * 60)
    logger.info("STEP 2: Extracting features")
    logger.info("=" * 60)
    feature_start = time.time()
    features_list = []
    errors = 0

    for i, cand in enumerate(candidates):
        try:
            features = extract_features(cand)
            features_list.append(features)
        except Exception as e:
            errors += 1
            cid = cand.get("candidate_id", f"index_{i}")
            logger.warning(f"Error extracting features for {cid}: {e}")

        if (i + 1) % 10000 == 0:
            logger.info(f"  Extracted features for {i + 1}/{len(candidates)} candidates...")

    logger.info(
        f"Feature extraction complete: {len(features_list)} ok, {errors} errors "
        f"({time.time() - feature_start:.1f}s)"
    )

    # -----------------------------------------------------------------------
    # Step 3: Score candidates
    # -----------------------------------------------------------------------
    logger.info("=" * 60)
    logger.info("STEP 3: Scoring candidates")
    logger.info("=" * 60)
    score_start = time.time()
    scored = []

    for i, f in enumerate(features_list):
        try:
            result = compute_composite_score(f)
            scored.append({
                "candidate_id": f["candidate_id"],
                "score": result["composite"],
                "components": result["components"],
                "honeypot_penalty": result["honeypot_penalty"],
                "features": f,
            })
        except Exception as e:
            logger.warning(f"Error scoring {f.get('candidate_id', '?')}: {e}")

        if (i + 1) % 10000 == 0:
            logger.info(f"  Scored {i + 1}/{len(features_list)} candidates...")

    logger.info(
        f"Scoring complete: {len(scored)} candidates scored ({time.time() - score_start:.1f}s)"
    )

    # -----------------------------------------------------------------------
    # Step 4: Sort and select top 100
    # -----------------------------------------------------------------------
    logger.info("=" * 60)
    logger.info("STEP 4: Sorting and selecting top 100")
    logger.info("=" * 60)
    sorted_candidates = sorted(
        scored,
        key=lambda c: (-c["score"], c["candidate_id"])
    )
    top_100 = sorted_candidates[:100]

    logger.info(f"Top 100 selected. Score range: {top_100[0]['score']:.4f} to {top_100[-1]['score']:.4f}")

    # Log some stats
    honeypot_count = sum(1 for c in top_100 if c["honeypot_penalty"])
    if honeypot_count > 0:
        logger.warning(f"Honeypot candidates in top 100: {honeypot_count}")
    else:
        logger.info("No honeypot candidates detected in top 100")

    # -----------------------------------------------------------------------
    # Step 5: Generate reasoning
    # -----------------------------------------------------------------------
    logger.info("=" * 60)
    logger.info("STEP 5: Generating reasoning")
    logger.info("=" * 60)
    reason_start = time.time()
    output_candidates = []

    for rank, cand in enumerate(top_100, 1):
        reasoning = generate_reasoning(
            cand["features"],
            {"composite": cand["score"], "components": cand["components"],
             "honeypot_penalty": cand["honeypot_penalty"]},
            rank,
        )
        output_candidates.append({
            "candidate_id": cand["candidate_id"],
            "score": cand["score"],
            "reasoning": reasoning,
        })

    logger.info(f"Reasoning generated for {len(output_candidates)} candidates ({time.time() - reason_start:.1f}s)")

    # -----------------------------------------------------------------------
    # Step 6: Write output CSV
    # -----------------------------------------------------------------------
    logger.info("=" * 60)
    logger.info("STEP 6: Writing submission CSV")
    logger.info("=" * 60)
    write_submission_csv(output_candidates, output_path)

    total_time = time.time() - pipeline_start
    logger.info("=" * 60)
    logger.info(f"PIPELINE COMPLETE in {total_time:.1f}s")
    logger.info(f"Output: {output_path}")
    logger.info("=" * 60)

    # Print top 5 for quick inspection
    logger.info("Top 5 candidates:")
    for i, c in enumerate(output_candidates[:5], 1):
        logger.info(f"  #{i}: {c['candidate_id']} (score: {c['score']:.4f})")
        logger.info(f"       {c['reasoning'][:120]}...")

    return total_time


def main():
    parser = argparse.ArgumentParser(
        description="Redrob Hackathon — Intelligent Candidate Ranking Pipeline"
    )
    parser.add_argument(
        "--candidates", required=True,
        help="Path to candidates file (JSONL, JSON, or .gz)"
    )
    parser.add_argument(
        "--out", required=True,
        help="Path to output submission CSV"
    )
    args = parser.parse_args()

    total_time = run_pipeline(args.candidates, args.out)

    if total_time > 300:
        logger.warning(
            f"Pipeline took {total_time:.0f}s — exceeds the 5-minute compute budget! "
            f"Optimize before submission."
        )
    else:
        logger.info(f"Within compute budget: {total_time:.0f}s / 300s")


if __name__ == "__main__":
    main()
