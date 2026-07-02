"""
Reasoning Generator — creates specific, factual, non-hallucinated reasoning strings.
Must pass Stage 4 manual review (6 checks: specific facts, JD connection,
honest concerns, no hallucination, variation, rank consistency).
"""


def generate_reasoning(candidate: dict, features: dict, dimension_scores: dict, 
                       rank: int, final_score: float) -> str:
    """Generate a specific, factual reasoning string for a candidate.
    
    Args:
        candidate: Full candidate profile dict
        features: Extracted features dict
        dimension_scores: Per-dimension scores dict
        rank: Assigned rank (1-100)
        final_score: Final composite score
        
    Returns:
        str: 1-2 sentence reasoning string
    """
    profile = candidate.get('profile', {})
    signals = candidate.get('redrob_signals', {})
    career = candidate.get('career_history', [])
    skills = candidate.get('skills', [])
    education = candidate.get('education', [])
    
    parts = []
    concerns = []
    
    # --- POSITIVE signals ---
    
    # Title and experience
    title = profile.get('current_title', 'Unknown')
    company = profile.get('current_company', 'Unknown')
    yoe = profile.get('years_of_experience', 0)
    parts.append(f"{title} at {company} with {yoe:.1f} yrs exp")
    
    # Core skill highlights (top 3 most relevant)
    relevant_skills = []
    core_keywords = {'python', 'nlp', 'machine learning', 'deep learning', 'embeddings',
                     'retrieval', 'vector', 'faiss', 'elasticsearch', 'ranking',
                     'pytorch', 'tensorflow', 'transformer', 'llm', 'bert', 'rag',
                     'recommendation', 'search', 'fine-tuning', 'lora', 'mlops',
                     'hugging face', 'langchain', 'docker', 'kubernetes',
                     'spark', 'kafka', 'aws', 'gcp'}
    for skill in skills:
        name = skill.get('name', '')
        if name.lower() in core_keywords or any(kw in name.lower() for kw in core_keywords):
            relevant_skills.append(name)
    
    if relevant_skills:
        top_skills = relevant_skills[:4]
        parts.append(f"key skills: {', '.join(top_skills)}")
    
    # Career highlights
    career_feat = features.get('career', {})
    if career_feat.get('production_ml_score', 0) > 0.3:
        parts.append("has production ML deployment experience")
    if career_feat.get('retrieval_ranking_score', 0) > 0.3:
        parts.append("experience in retrieval/ranking systems")
    if career_feat.get('product_company_ratio', 0) >= 0.8:
        parts.append("strong product-company background")
    
    # Education highlight
    if education:
        best_edu = education[0]
        degree = best_edu.get('degree', '')
        field = best_edu.get('field_of_study', '')
        tier = best_edu.get('tier', 'unknown')
        if tier in ('tier_1', 'tier_2'):
            parts.append(f"{degree} in {field} ({tier.replace('_', ' ')})")
    
    # Behavioral highlights
    response_rate = signals.get('recruiter_response_rate', 0)
    notice_days = signals.get('notice_period_days', 90)
    github = signals.get('github_activity_score', -1)
    
    if response_rate >= 0.7:
        parts.append(f"strong recruiter engagement ({response_rate:.0%} response rate)")
    
    if notice_days <= 30:
        parts.append(f"available quickly ({notice_days}d notice)")
    
    if github > 30:
        parts.append(f"active on GitHub (score: {github:.0f})")
    
    # Location
    location = profile.get('location', '')
    country = profile.get('country', '')
    if country.lower() == 'india':
        preferred_cities = ['pune', 'noida', 'hyderabad', 'bangalore', 'bengaluru',
                           'mumbai', 'delhi', 'gurgaon', 'gurugram']
        if any(c in location.lower() for c in preferred_cities):
            parts.append(f"based in {location} (preferred location)")
    
    # --- CONCERNS ---
    
    if yoe < 4:
        concerns.append(f"slightly below preferred experience range ({yoe:.1f} yrs vs 5-9 target)")
    elif yoe > 10:
        concerns.append(f"above preferred experience band ({yoe:.1f} yrs)")
    
    if response_rate < 0.3:
        concerns.append(f"low recruiter response rate ({response_rate:.0%})")
    
    if notice_days > 90:
        concerns.append(f"long notice period ({notice_days} days)")
    
    if career_feat.get('job_hopping_penalty', 0) > 0.5:
        concerns.append("frequent job changes")
    
    if career_feat.get('product_company_ratio', 0) < 0.3:
        concerns.append("mostly consulting/services background")
    
    if not signals.get('open_to_work_flag', False):
        concerns.append("not currently marked as open to work")
    
    if country.lower() != 'india' and not signals.get('willing_to_relocate', False):
        concerns.append(f"based in {country}, not willing to relocate")
    
    # --- BUILD REASONING ---
    
    # Positive summary
    reasoning = "; ".join(parts[:5])  # Cap at 5 positive points
    
    # Add concerns for lower-ranked candidates
    if concerns:
        if rank <= 20:
            # For top candidates, mention 1 concern max
            reasoning += f". Minor concern: {concerns[0]}"
        elif rank <= 60:
            # For mid-ranked, mention 1-2 concerns
            concern_str = "; ".join(concerns[:2])
            reasoning += f". Concerns: {concern_str}"
        else:
            # For lower-ranked, be more candid
            concern_str = "; ".join(concerns[:3])
            reasoning += f". Notable gaps: {concern_str}"
    else:
        reasoning += "."
    
    # Ensure it's not too long (keep to ~2 sentences)
    if len(reasoning) > 350:
        reasoning = reasoning[:347] + "..."
    
    return reasoning
