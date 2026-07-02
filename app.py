"""
Streamlit Sandbox Demo — Interactive Candidate Ranking Interface
Run: streamlit run app.py
"""
import streamlit as st
import json
import csv
import time
import io
from pathlib import Path

# Add parent to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent))

from src.loader import load_json, load_candidates_list
from src.honeypot import detect_honeypot
from src.filters import apply_hard_filters
from src.features import extract_all_features
from src.scorer import compute_composite_score, compute_dimension_scores
from src.behavioral import compute_hireability_multiplier
from src.ranker import rank_candidates
from src.reasoning import generate_reasoning


# ─────────────────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Redrob AI Ranker",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────────────────
# Custom CSS
# ─────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    .stApp { font-family: 'Inter', sans-serif; }
    
    .main-header {
        text-align: center;
        padding: 30px 0 10px 0;
    }
    .main-header h1 {
        font-size: 2.4rem;
        font-weight: 800;
        background: linear-gradient(135deg, #60a5fa, #a78bfa, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
    }
    .main-header p {
        color: #94a3b8;
        font-size: 1.05rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #1e293b, #0f172a);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 20px;
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 800;
        color: #60a5fa;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #94a3b8;
        margin-top: 4px;
    }
    
    .candidate-card {
        background: linear-gradient(135deg, #1e293b, #0f172a);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 12px;
    }
    .candidate-rank {
        font-size: 1.6rem;
        font-weight: 800;
        color: #60a5fa;
    }
    .candidate-name {
        font-size: 1.1rem;
        font-weight: 600;
        color: #e2e8f0;
    }
    .candidate-detail {
        font-size: 0.9rem;
        color: #94a3b8;
    }
    .candidate-score {
        font-size: 1.2rem;
        font-weight: 700;
        color: #34d399;
    }
    
    .honeypot-badge {
        background: #dc2626;
        color: white;
        padding: 2px 10px;
        border-radius: 8px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .pass-badge {
        background: #059669;
        color: white;
        padding: 2px 10px;
        border-radius: 8px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .fail-badge {
        background: #d97706;
        color: white;
        padding: 2px 10px;
        border-radius: 8px;
        font-size: 0.75rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🎯 Redrob AI Candidate Ranker</h1>
    <p>Intelligent Candidate Discovery & Ranking System — India Runs Data & AI Challenge</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ─────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────
with st.sidebar:
    st.header("📂 Upload Candidates")
    uploaded_file = st.file_uploader(
        "Upload candidates file (.json or .jsonl)",
        type=["json", "jsonl"],
        help="Upload a JSON array or JSONL file with candidate profiles"
    )
    
    st.divider()
    
    st.header("⚙️ Settings")
    top_n = st.slider("Top N candidates to return", 10, 100, 100, 10)
    show_honeypots = st.checkbox("Show detected honeypots", value=True)
    show_rejected = st.checkbox("Show rejected candidates", value=False)
    
    st.divider()
    
    st.header("📋 About")
    st.markdown("""
    **Role:** Senior AI Engineer (Founding Team)  
    **Company:** Redrob AI  
    **Location:** Pune/Noida, India  
    **Experience:** 5-9 years preferred  
    
    This system uses a **7-stage pipeline**:
    1. Load & Parse
    2. Honeypot Detection
    3. Hard-Filter Screening
    4. Feature Engineering
    5. Multi-Dimensional Scoring
    6. Behavioral Multiplier
    7. Ranking & Reasoning
    """)


# ─────────────────────────────────────────────────────────
# Main Logic
# ─────────────────────────────────────────────────────────
def run_pipeline(candidates: list[dict], top_n: int = 100):
    """Run the full ranking pipeline on uploaded candidates."""
    results = {
        'total': len(candidates),
        'honeypots': [],
        'rejected': [],
        'scored': [],
        'ranked': [],
        'stats': {},
    }
    
    # Stage 1: Honeypot Detection
    non_honeypots = []
    for c in candidates:
        is_hp, flags = detect_honeypot(c)
        if is_hp:
            results['honeypots'].append({
                'candidate_id': c['candidate_id'],
                'title': c.get('profile', {}).get('current_title', 'Unknown'),
                'company': c.get('profile', {}).get('current_company', 'Unknown'),
                'flags': flags,
            })
        else:
            non_honeypots.append(c)
    
    # Stage 2: Hard Filters
    filtered = []
    for c in non_honeypots:
        passes, reason = apply_hard_filters(c)
        if passes:
            filtered.append(c)
        else:
            results['rejected'].append({
                'candidate_id': c['candidate_id'],
                'title': c.get('profile', {}).get('current_title', 'Unknown'),
                'reason': reason,
            })
    
    # Stage 3-5: Feature Engineering + Scoring + Behavioral
    scored = []
    for c in filtered:
        features = extract_all_features(c)
        base_score = compute_composite_score(features)
        multiplier = compute_hireability_multiplier(c)
        final_score = base_score * multiplier
        dim_scores = compute_dimension_scores(features)
        
        scored.append({
            'candidate_id': c['candidate_id'],
            'candidate': c,
            'features': features,
            'base_score': base_score,
            'multiplier': multiplier,
            'final_score': final_score,
            'dim_scores': dim_scores,
        })
    
    results['scored'] = scored
    
    # Stage 6: Rank
    ranked = rank_candidates(scored, top_n=top_n)
    
    # Stage 7: Reasoning
    for entry in ranked:
        c = entry['candidate']
        reasoning = generate_reasoning(
            c, entry['features'], entry['dim_scores'],
            entry['rank'], entry['final_score']
        )
        entry['reasoning'] = reasoning
    
    results['ranked'] = ranked
    
    results['stats'] = {
        'total': len(candidates),
        'honeypots': len(results['honeypots']),
        'passed_filters': len(filtered),
        'top_1_score': ranked[0]['final_score'] if ranked else 0,
        'top_10_avg': sum(r['final_score'] for r in ranked[:10]) / min(10, len(ranked)) if ranked else 0,
    }
    
    return results


if uploaded_file:
    # Parse uploaded file
    with st.spinner("Loading candidates..."):
        content = uploaded_file.read().decode('utf-8')
        
        if uploaded_file.name.endswith('.jsonl'):
            candidates = []
            for line in content.strip().split('\n'):
                if line.strip():
                    candidates.append(json.loads(line))
        else:
            data = json.loads(content)
            candidates = data if isinstance(data, list) else [data]
    
    st.success(f"✅ Loaded **{len(candidates)}** candidates from `{uploaded_file.name}`")
    
    # Run pipeline
    with st.spinner("🔄 Running ranking pipeline..."):
        start = time.time()
        results = run_pipeline(candidates, top_n=top_n)
        runtime = time.time() - start
    
    # ─────────────────────────────────────────────────────
    # Metrics Row
    # ─────────────────────────────────────────────────────
    st.subheader("📊 Pipeline Statistics")
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Total Loaded", results['stats']['total'])
    with col2:
        st.metric("🕵️ Honeypots", results['stats']['honeypots'])
    with col3:
        st.metric("✅ Passed Filters", results['stats']['passed_filters'])
    with col4:
        st.metric("🏆 Top-1 Score", f"{results['stats']['top_1_score']:.4f}")
    with col5:
        st.metric("⏱️ Runtime", f"{runtime:.2f}s")
    
    st.divider()
    
    # ─────────────────────────────────────────────────────
    # Ranked Candidates
    # ─────────────────────────────────────────────────────
    st.subheader(f"🏆 Top {len(results['ranked'])} Ranked Candidates")
    
    for entry in results['ranked']:
        c = entry['candidate']
        profile = c.get('profile', {})
        signals = c.get('redrob_signals', {})
        
        with st.expander(
            f"**#{entry['rank']}** — {profile.get('current_title', 'Unknown')} at {profile.get('current_company', 'Unknown')} "
            f"| {profile.get('years_of_experience', 0):.1f} yrs "
            f"| Score: **{entry['final_score']:.4f}**"
        ):
            col_a, col_b = st.columns([2, 1])
            
            with col_a:
                st.markdown(f"**Reasoning:** {entry['reasoning']}")
                st.markdown(f"**Location:** {profile.get('location', 'N/A')}, {profile.get('country', 'N/A')}")
                
                # Skills
                skills = c.get('skills', [])
                if skills:
                    skill_str = ", ".join([f"{s['name']} ({s.get('proficiency', 'unknown')})" for s in skills[:8]])
                    st.markdown(f"**Skills:** {skill_str}")
                
                # Career
                career = c.get('career_history', [])
                if career:
                    st.markdown("**Career History:**")
                    for job in career[:3]:
                        duration = job.get('duration_months', 0)
                        current = " *(current)*" if job.get('is_current') else ""
                        st.markdown(f"- {job.get('title', 'N/A')} at {job.get('company', 'N/A')} — {duration} months{current}")
            
            with col_b:
                st.markdown("**Score Breakdown:**")
                dim = entry['dim_scores']
                for dim_name, dim_value in dim.items():
                    st.progress(min(dim_value, 1.0), text=f"{dim_name}: {dim_value:.3f}")
                
                st.markdown(f"**Base Score:** {entry['base_score']:.4f}")
                st.markdown(f"**Multiplier:** {entry['multiplier']:.3f}")
                st.markdown(f"**Final Score:** {entry['final_score']:.4f}")
    
    st.divider()
    
    # ─────────────────────────────────────────────────────
    # Honeypots Section
    # ─────────────────────────────────────────────────────
    if show_honeypots and results['honeypots']:
        st.subheader(f"🕵️ Detected Honeypots ({len(results['honeypots'])})")
        for hp in results['honeypots'][:20]:
            st.markdown(
                f"<span class='honeypot-badge'>HONEYPOT</span> **{hp['candidate_id']}** — "
                f"{hp['title']} at {hp['company']} — Flags: {', '.join(hp['flags'][:3])}",
                unsafe_allow_html=True
            )
    
    # ─────────────────────────────────────────────────────
    # Rejected Section
    # ─────────────────────────────────────────────────────
    if show_rejected and results['rejected']:
        st.subheader(f"❌ Rejected Candidates ({len(results['rejected'])})")
        reject_df_data = [
            {"ID": r['candidate_id'], "Title": r['title'], "Reason": r['reason']}
            for r in results['rejected'][:50]
        ]
        st.dataframe(reject_df_data, use_container_width=True)
    
    st.divider()
    
    # ─────────────────────────────────────────────────────
    # Download CSV
    # ─────────────────────────────────────────────────────
    st.subheader("📥 Download Submission")
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['candidate_id', 'rank', 'score', 'reasoning'])
    for entry in results['ranked']:
        writer.writerow([
            entry['candidate_id'],
            entry['rank'],
            round(entry['final_score'], 4),
            entry['reasoning']
        ])
    
    csv_data = output.getvalue()
    
    st.download_button(
        label="⬇️ Download submission.csv",
        data=csv_data,
        file_name="submission.csv",
        mime="text/csv",
        type="primary"
    )

else:
    # ─────────────────────────────────────────────────────
    # Landing State
    # ─────────────────────────────────────────────────────
    st.info("👈 Upload a candidates JSON/JSONL file from the sidebar to begin ranking.")
    
    st.subheader("🔧 How It Works")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### 1️⃣ Upload
        Upload your `sample_candidates.json` or `candidates.jsonl` file. The system accepts both formats.
        """)
    
    with col2:
        st.markdown("""
        ### 2️⃣ Analyze
        The 7-stage pipeline runs automatically: honeypot detection → hard filters → feature engineering → scoring → behavioral multiplier → ranking → reasoning.
        """)
    
    with col3:
        st.markdown("""
        ### 3️⃣ Download
        Review the ranked candidates with full explanations, then download the submission CSV.
        """)
    
    st.divider()
    
    st.subheader("📋 Pipeline Architecture")
    st.markdown("""
    | Stage | Name | Description |
    |-------|------|-------------|
    | 0 | **Load & Parse** | Stream JSONL/JSON candidates efficiently |
    | 1 | **Honeypot Detection** | Flag impossible profiles (salary inversion, title-desc mismatch, keyword stuffing) |
    | 2 | **Hard Screening** | Reject non-relevant titles, out-of-range experience, consulting-only careers |
    | 3 | **Feature Engineering** | Extract skill-match, career, education, and behavioral features |
    | 4 | **Multi-Dimensional Scoring** | Weighted composite score across 7 dimensions |
    | 5 | **Behavioral Multiplier** | Adjust scores by practical hireability (notice period, response rate, recency) |
    | 6 | **Rank & Reason** | Sort, tie-break, and generate per-candidate factual reasoning |
    """)
