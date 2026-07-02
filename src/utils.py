"""
Shared utilities for the Redrob candidate ranking system.
"""
import csv
import os


def write_submission_csv(ranked_candidates: list[dict], output_path: str) -> None:
    """Write the final submission CSV.
    
    Args:
        ranked_candidates: List of dicts with 'candidate_id', 'rank', 'final_score', 'reasoning'
        output_path: Path to write the CSV
    """
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['candidate_id', 'rank', 'score', 'reasoning'])
        
        for candidate in ranked_candidates:
            writer.writerow([
                candidate['candidate_id'],
                candidate['rank'],
                f"{candidate['final_score']:.4f}",
                candidate['reasoning']
            ])
    
    print(f"Submission written to {output_path} ({len(ranked_candidates)} candidates)")


def print_stats(stats: dict) -> None:
    """Print pipeline statistics."""
    print("\n" + "=" * 60)
    print("PIPELINE STATISTICS")
    print("=" * 60)
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.4f}")
        else:
            print(f"  {key}: {value}")
    print("=" * 60)
