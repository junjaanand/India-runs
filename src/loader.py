"""
Candidate data loader — streams JSONL for memory efficiency.
"""
import json
import gzip
from pathlib import Path
from typing import Generator, Optional


def load_candidates(filepath: str, limit: Optional[int] = None) -> Generator[dict, None, None]:
    """Stream candidates from JSONL or gzipped JSONL file.
    
    Args:
        filepath: Path to candidates.jsonl or candidates.jsonl.gz
        limit: Optional max number of candidates to load (for testing)
        
    Yields:
        dict: Each candidate profile
    """
    path = Path(filepath)
    count = 0
    
    if path.suffix == '.gz':
        opener = gzip.open
    else:
        opener = open
    
    with opener(path, 'rt', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                candidate = json.loads(line)
                yield candidate
                count += 1
                if limit and count >= limit:
                    break
            except json.JSONDecodeError as e:
                print(f"Warning: Skipping malformed line: {e}")
                continue


def load_candidates_list(filepath: str, limit: Optional[int] = None) -> list[dict]:
    """Load all candidates into memory as a list.
    
    Args:
        filepath: Path to candidates.jsonl or candidates.jsonl.gz
        limit: Optional max number of candidates to load
        
    Returns:
        List of candidate dicts
    """
    return list(load_candidates(filepath, limit))


def load_json(filepath: str) -> list[dict]:
    """Load candidates from a JSON array file (e.g., sample_candidates.json).
    
    Args:
        filepath: Path to JSON file
        
    Returns:
        List of candidate dicts
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    elif isinstance(data, dict):
        return [data]
    else:
        raise ValueError(f"Unexpected JSON structure in {filepath}")
