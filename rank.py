"""
Redrob AI Candidate Ranking System — Main Entry Point

Usage:
    python rank.py --candidates ./candidates.jsonl --out ./output/submission.csv
    python rank.py --candidates ./sample_candidates.json --out ./output/test_submission.csv --format json
"""
import argparse
import sys
import time
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.loader import load_candidates, load_json
from src.honeypot import detect_honeypot
from src.filters import apply_hard_filters
from src.features import extract_all_features
from src.scorer import compute_composite_score, compute_dimension_scores
from src.behavioral import compute_hireability_multiplier
from src.ranker import rank_candidates
from src.reasoning import generate_reasoning
from src.utils import write_submission_csv, print_stats


def main():
    parser = argparse.ArgumentParser(
        description='Redrob AI Candidate Ranking System — Intelligent Candidate Discovery'
    )
    parser.add_argument(
        '--candidates', '-c',
        required=True,
        help='Path to candidates file (JSONL, gzipped JSONL, or JSON)'
    )
    parser.add_argument(
        '--out', '-o',
        default='./output/submission.csv',
        help='Output path for submission CSV (default: ./output/submission.csv)'
    )
    parser.add_argument(
        '--format', '-f',
        choices=['jsonl', 'json', 'auto'],
        default='auto',
        help='Input file format (default: auto-detect)'
    )
    parser.add_argument(
        '--limit', '-l',
        type=int,
        default=None,
        help='Limit number of candidates to process (for testing)'
    )
    parser.add_argument(
        '--top-n', '-n',
        type=int,
        default=100,
        help='Number of top candidates to output (default: 100)'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Print detailed progress'
    )
    
    args = parser.parse_args()
    
    start_time = time.time()
    
    # --- Stage 0: Load candidates ---
    print(f"[Stage 0] Loading candidates from {args.candidates}...")
    
    file_ext = os.path.splitext(args.candidates)[1].lower()
    if args.format == 'json' or (args.format == 'auto' and file_ext == '.json'):
        candidates = load_json(args.candidates)
        if args.limit:
            candidates = candidates[:args.limit]
    else:
        candidates = list(load_candidates(args.candidates, limit=args.limit))
    
    total_loaded = len(candidates)
    print(f"  Loaded {total_loaded} candidates")
    
    # --- Stage 1: Honeypot detection ---
    print(f"[Stage 1] Detecting honeypots...")
    honeypot_ids = set()
    honeypot_details = {}
    
    for candidate in candidates:
        cid = candidate.get('candidate_id', '')
        is_honeypot, flags = detect_honeypot(candidate)
        if is_honeypot:
            honeypot_ids.add(cid)
            honeypot_details[cid] = flags
    
    print(f"  Detected {len(honeypot_ids)} honeypots")
    if args.verbose and honeypot_ids:
        for cid in list(honeypot_ids)[:5]:
            print(f"    {cid}: {honeypot_details[cid]}")
    
    # --- Stage 2: Hard-filter coarse screen ---
    print(f"[Stage 2] Applying hard filters...")
    filtered_candidates = []
    rejection_counts = {}
    
    for candidate in candidates:
        cid = candidate.get('candidate_id', '')
        
        # Skip honeypots
        if cid in honeypot_ids:
            continue
        
        passes, reason = apply_hard_filters(candidate)
        if passes:
            filtered_candidates.append(candidate)
        else:
            rejection_counts[reason.split('(')[0]] = rejection_counts.get(reason.split('(')[0], 0) + 1
    
    print(f"  Passed filters: {len(filtered_candidates)} / {total_loaded - len(honeypot_ids)}")
    if args.verbose:
        for reason, count in sorted(rejection_counts.items(), key=lambda x: -x[1]):
            print(f"    Rejected ({reason}): {count}")
    
    # --- Stage 3: Feature engineering ---
    print(f"[Stage 3] Extracting features...")
    candidate_features = []
    
    for candidate in filtered_candidates:
        features = extract_all_features(candidate)
        candidate_features.append({
            'candidate': candidate,
            'features': features,
        })
    
    print(f"  Features extracted for {len(candidate_features)} candidates")
    
    # --- Stage 4: Multi-dimensional scoring ---
    print(f"[Stage 4] Computing scores...")
    scored_candidates = []
    
    for item in candidate_features:
        candidate = item['candidate']
        features = item['features']
        
        base_score = compute_composite_score(features)
        dimension_scores = compute_dimension_scores(features)
        
        scored_candidates.append({
            'candidate_id': candidate['candidate_id'],
            'candidate': candidate,
            'features': features,
            'base_score': base_score,
            'dimension_scores': dimension_scores,
        })
    
    # --- Stage 5: Behavioral multiplier ---
    print(f"[Stage 5] Applying behavioral multipliers...")
    
    for item in scored_candidates:
        multiplier = compute_hireability_multiplier(item['candidate'])
        item['multiplier'] = multiplier
        item['final_score'] = item['base_score'] * multiplier
    
    # --- Stage 6: Final ranking ---
    print(f"[Stage 6] Ranking top {args.top_n}...")
    ranked = rank_candidates(scored_candidates, top_n=args.top_n)
    
    # Verify no honeypots in top 100
    honeypots_in_top = sum(1 for c in ranked if c['candidate_id'] in honeypot_ids)
    if honeypots_in_top > 0:
        print(f"  WARNING: {honeypots_in_top} honeypots detected in top {args.top_n}!")
    
    # --- Stage 7: Reasoning generation ---
    print(f"[Stage 7] Generating reasoning...")
    
    for item in ranked:
        reasoning = generate_reasoning(
            candidate=item['candidate'],
            features=item['features'],
            dimension_scores=item['dimension_scores'],
            rank=item['rank'],
            final_score=item['final_score']
        )
        item['reasoning'] = reasoning
    
    # --- Output ---
    write_submission_csv(ranked, args.out)
    
    elapsed = time.time() - start_time
    
    # Print stats
    stats = {
        'Total candidates loaded': total_loaded,
        'Honeypots detected': len(honeypot_ids),
        'Passed hard filters': len(filtered_candidates),
        'Filter pass rate': f"{len(filtered_candidates)/max(total_loaded,1)*100:.1f}%",
        'Top-1 score': ranked[0]['final_score'] if ranked else 0,
        'Top-10 avg score': sum(c['final_score'] for c in ranked[:10])/min(10, len(ranked)) if ranked else 0,
        'Top-100 avg score': sum(c['final_score'] for c in ranked)/len(ranked) if ranked else 0,
        'Honeypots in top 100': honeypots_in_top,
        'Total runtime': f"{elapsed:.1f}s",
    }
    print_stats(stats)
    
    if args.verbose and ranked:
        print("\nTop 10 candidates:")
        for c in ranked[:10]:
            p = c['candidate']['profile']
            print(f"  Rank {c['rank']}: {c['candidate_id']} | "
                  f"{p['current_title']} at {p['current_company']} | "
                  f"{p['years_of_experience']}yr | "
                  f"Score: {c['final_score']:.4f}")
    
    print(f"\nDone! Output: {args.out}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
