"""
Final Ranking — sorts candidates and selects top 100.
"""
from typing import Optional


def rank_candidates(
    scored_candidates: list[dict],
    top_n: int = 100
) -> list[dict]:
    """Rank candidates by final score and return top N.
    
    Args:
        scored_candidates: List of dicts with 'candidate_id', 'final_score', etc.
        top_n: Number of top candidates to return
        
    Returns:
        List of top N candidates with ranks assigned
    """
    # Sort by score descending (rounded to 4 decimal places to match CSV output),
    # then by candidate_id ascending (tie-break)
    sorted_candidates = sorted(
        scored_candidates,
        key=lambda x: (-round(x['final_score'], 4), x['candidate_id'])
    )
    
    # Take top N
    top_candidates = sorted_candidates[:top_n]
    
    # Assign ranks
    for i, candidate in enumerate(top_candidates, start=1):
        candidate['rank'] = i
    
    return top_candidates
