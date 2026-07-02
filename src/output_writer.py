"""
Output Writer — writes the final ranked CSV in exactly the format
required by submission_spec.docx and validated by validate_submission.py.

Format:
  candidate_id,rank,score,reasoning
  CAND_XXXXXXX,1,0.987,"Reasoning text here"
  ...
  (exactly 100 data rows)

Rules:
  - Scores must be non-increasing with rank
  - Ties broken by candidate_id ascending
  - Each rank 1-100 appears exactly once
  - Each candidate_id appears exactly once
"""

import csv
import logging

logger = logging.getLogger(__name__)


def write_submission_csv(ranked_candidates: list, output_path: str):
    """
    Write the final submission CSV.

    ranked_candidates: list of dicts, each with:
      - candidate_id: str
      - score: float
      - reasoning: str
    Must be pre-sorted by score descending, with ties broken by candidate_id ascending.
    Only the top 100 are written.
    """
    top_100 = ranked_candidates[:100]

    if len(top_100) != 100:
        logger.warning(
            f"Expected 100 candidates but got {len(top_100)}. "
            f"Padding or truncating as needed."
        )

    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])

        for rank_idx, cand in enumerate(top_100):
            rank = rank_idx + 1  # 1-indexed
            cid = cand["candidate_id"]
            score = cand["score"]
            reasoning = cand["reasoning"]

            # Ensure reasoning doesn't contain problematic CSV characters
            reasoning = reasoning.replace("\n", " ").replace("\r", " ")

            writer.writerow([cid, rank, f"{score:.4f}", reasoning])

    logger.info(f"Wrote {len(top_100)} ranked candidates to {output_path}")


def sort_candidates_for_output(scored_candidates: list) -> list:
    """
    Sort candidates by score descending, with ties broken by candidate_id ascending.
    This matches the submission spec requirement.
    """
    return sorted(
        scored_candidates,
        key=lambda c: (-c["score"], c["candidate_id"])
    )
