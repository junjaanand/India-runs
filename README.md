# Redrob AI — Intelligent Candidate Discovery & Ranking System

## Overview

An AI-powered candidate ranking system for the India Runs Data & AI Challenge. This system goes beyond keyword matching to intelligently rank 100,000 candidates for a Senior AI Engineer role at Redrob AI.

## Architecture

**7-Stage Pipeline:**
1. **Load & Parse** — Stream 100K candidate profiles from JSONL
2. **Honeypot Detection** — Identify ~80 candidates with impossible profiles
3. **Hard-Filter Screen** — Apply JD disqualifiers (non-relevant titles, consulting-only careers, experience range)
4. **Feature Engineering** — Extract skill-match, career-match, education, and behavioral features
5. **Multi-Dimensional Scoring** — Weighted composite across 7 dimensions
6. **Behavioral Multiplier** — Adjust for practical hireability (response rate, notice period, activity)
7. **Reasoning Generation** — Specific, factual, non-templated explanations

## Key Design Decisions

- **Career descriptions > skill keywords**: The JD explicitly warns against keyword matching. We analyze career descriptions for evidence of production ML, retrieval, and ranking work.
- **Honeypot-first**: Detecting impossible profiles prevents disqualification (>10% honeypot rate in top 100).
- **Behavioral multipliers**: A perfect-on-paper candidate who hasn't logged in for 6 months isn't actually available.
- **No LLM API calls**: Runs entirely on CPU within 5 minutes. Uses rule-based feature engineering and weighted scoring.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

### Full ranking (100K candidates)
```bash
python rank.py --candidates ./candidates.jsonl --out ./output/submission.csv
```

### Test with sample data
```bash
python rank.py --candidates ./sample_candidates.json --out ./output/test.csv --format json --verbose
```

### Validate submission
```bash
python validate_submission.py output/submission.csv
```

### Interactive Demo (Streamlit)
```bash
streamlit run app.py
```
Then upload `sample_candidates.json` via the sidebar to see the full pipeline in action.

## Compute Environment

- **Runtime**: < 5 minutes on CPU (actual: **23.6 seconds** for 100K candidates)
- **Memory**: < 16 GB RAM
- **No GPU** required
- **No network** calls during ranking
- **Python 3.12**

## Project Structure

```
redrob-ranker/
├── rank.py                 # Main CLI entry point
├── app.py                  # Streamlit interactive demo
├── methodology.html        # Methodology deck (open in browser, print to PDF)
├── requirements.txt        # Dependencies
├── README.md               # This file
├── submission_metadata.yaml # Hackathon metadata
├── src/
│   ├── config.py           # JD requirements, weights, thresholds
│   ├── loader.py           # JSONL streaming loader
│   ├── honeypot.py         # Honeypot detection heuristics
│   ├── filters.py          # Hard-filter coarse screening
│   ├── features.py         # Feature engineering pipeline
│   ├── scorer.py           # Multi-dimensional scoring engine
│   ├── behavioral.py       # Behavioral multiplier
│   ├── ranker.py           # Final ranking & top-100 selection
│   ├── reasoning.py        # Per-candidate reasoning generator
│   └── utils.py            # Shared utilities
├── output/
│   └── submission.csv      # Final output (100 ranked candidates)
└── validate_submission.py  # From challenge bundle
```

## Methodology

This system treats candidate ranking as a multi-dimensional scoring problem, not a keyword-matching exercise. We parse the JD to identify must-have skills (embeddings, vector DBs, Python, ranking evaluation), career signals (production ML deployment, product company experience), and behavioral indicators (responsiveness, platform engagement). Each candidate is scored across 7 weighted dimensions, with a behavioral multiplier adjusting for practical hireability. Honeypot candidates with impossible profiles are detected and excluded. The result is an explainable, fast, production-ready ranking system.

See `methodology.html` for the full methodology deck (open in browser and print to PDF).

## Results

| Metric | Value |
|--------|-------|
| Total candidates processed | 100,000 |
| Honeypots detected | 455 |
| Honeypots in top 100 | **0** |
| Candidates passing hard filters | 48,792 |
| Top-1 score | 1.2962 |
| Top-10 avg score | 1.1609 |
| Runtime | **23.6 seconds** |
| Validation | ✅ Passes `validate_submission.py` |
