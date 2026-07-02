"""
Honeypot Detection — identifies candidates with subtly impossible profiles.
The dataset contains ~80 honeypot candidates. >10% in top 100 = DISQUALIFICATION.
"""
from datetime import datetime, date
from typing import Optional


def detect_honeypot(candidate: dict) -> tuple[bool, list[str]]:
    """Check if a candidate is a honeypot.
    
    Args:
        candidate: Full candidate profile dict
        
    Returns:
        (is_honeypot, list_of_red_flags)
    """
    flags = []
    
    # 1. Salary min > max
    signals = candidate.get('redrob_signals', {})
    salary = signals.get('expected_salary_range_inr_lpa', {})
    sal_min = salary.get('min', 0)
    sal_max = salary.get('max', 0)
    if sal_min > 0 and sal_max > 0 and sal_min > sal_max:
        flags.append(f"salary_min({sal_min})>salary_max({sal_max})")
    
    # 2. Expert proficiency with 0 duration
    skills = candidate.get('skills', [])
    expert_zero_duration = 0
    for skill in skills:
        if skill.get('proficiency') == 'expert' and skill.get('duration_months', -1) == 0:
            expert_zero_duration += 1
    if expert_zero_duration >= 3:
        flags.append(f"expert_zero_duration_count={expert_zero_duration}")
    
    # 3. Too many expert skills with 0 endorsements
    expert_no_endorsement = sum(
        1 for s in skills
        if s.get('proficiency') == 'expert' and s.get('endorsements', 0) == 0
    )
    if expert_no_endorsement >= 5:
        flags.append(f"expert_no_endorsements={expert_no_endorsement}")
    
    # 4. Career timeline impossibilities
    career = candidate.get('career_history', [])
    for job in career:
        # Duration doesn't match dates
        start_str = job.get('start_date')
        end_str = job.get('end_date')
        duration = job.get('duration_months', 0)
        
        if start_str and end_str:
            try:
                start = datetime.strptime(start_str, '%Y-%m-%d').date()
                end = datetime.strptime(end_str, '%Y-%m-%d').date()
                actual_months = (end.year - start.year) * 12 + (end.month - start.month)
                
                # If stated duration is wildly off from actual
                if actual_months > 0 and duration > 0:
                    if abs(actual_months - duration) > max(12, actual_months * 0.5):
                        flags.append(f"duration_mismatch({job.get('company')}): stated={duration}mo, actual={actual_months}mo")
                
                # End before start
                if end < start:
                    flags.append(f"end_before_start({job.get('company')})")
                    
                # Impossibly long tenure at a company
                if actual_months > 240:  # >20 years at one company
                    flags.append(f"impossible_tenure({job.get('company')}): {actual_months}mo")
                    
            except (ValueError, TypeError):
                pass
    
    # 5. Experience years vs career history total
    profile = candidate.get('profile', {})
    stated_yoe = profile.get('years_of_experience', 0)
    total_career_months = sum(j.get('duration_months', 0) for j in career)
    total_career_years = total_career_months / 12
    if stated_yoe > 0 and total_career_years > 0:
        if stated_yoe > total_career_years * 2 + 2:  # Stated way more than career shows
            flags.append(f"yoe_inflation: stated={stated_yoe}, career_total={total_career_years:.1f}")
    
    # 6. Massive title-description mismatch detection
    for job in career:
        title = (job.get('title', '') or '').lower()
        desc = (job.get('description', '') or '').lower()
        
        # Check for extreme mismatches
        mismatches = [
            # Title says X but description is about Y
            ('civil engineer', ['marketing', 'brand design', 'social media', 'advertising', 'seo']),
            ('mechanical engineer', ['marketing', 'brand design', 'content writing', 'social media']),
            ('accountant', ['machine learning', 'neural network', 'deep learning', 'nlp']),
            ('marketing', ['circuit design', 'structural analysis', 'civil', 'plumbing']),
            ('hr manager', ['compiler', 'kernel', 'operating system', 'firmware']),
            ('content writer', ['chemical engineering', 'metallurgy', 'thermodynamics']),
            ('sales', ['quantum computing', 'genomics', 'bioinformatics']),
        ]
        for title_key, desc_keys in mismatches:
            if title_key in title:
                match_count = sum(1 for k in desc_keys if k in desc)
                if match_count >= 2:
                    flags.append(f"title_desc_mismatch({job.get('title')}): desc about {[k for k in desc_keys if k in desc]}")
    
    # 7. All behavioral signals at impossibly perfect values
    perfect_signals = 0
    if signals.get('profile_completeness_score', 0) >= 99:
        perfect_signals += 1
    if signals.get('recruiter_response_rate', 0) >= 0.99:
        perfect_signals += 1
    if signals.get('interview_completion_rate', 0) >= 0.99:
        perfect_signals += 1
    if signals.get('offer_acceptance_rate', 0) >= 0.99:
        perfect_signals += 1
    if signals.get('github_activity_score', -1) >= 99:
        perfect_signals += 1
    if perfect_signals >= 4:
        flags.append(f"impossibly_perfect_signals={perfect_signals}")
    
    # 8. Skill keyword stuffing: Many advanced/expert AI skills but no AI career
    ai_skill_keywords = {'nlp', 'machine learning', 'deep learning', 'neural network',
                         'tensorflow', 'pytorch', 'cnn', 'rnn', 'transformer',
                         'gans', 'computer vision', 'llm', 'fine-tuning',
                         'rag', 'embeddings', 'bert', 'gpt'}
    advanced_ai_skills = 0
    for skill in skills:
        name_lower = skill.get('name', '').lower()
        if any(kw in name_lower for kw in ai_skill_keywords):
            if skill.get('proficiency') in ('advanced', 'expert'):
                advanced_ai_skills += 1
    
    # Check if career history has any AI content
    all_descriptions = ' '.join(j.get('description', '') for j in career).lower()
    ai_career_evidence = sum(1 for kw in ['machine learning', 'deep learning', 'model', 'training',
                                           'neural', 'nlp', 'prediction', 'classification',
                                           'embedding', 'vector', 'retrieval']
                            if kw in all_descriptions)
    
    if advanced_ai_skills >= 8 and ai_career_evidence <= 1:
        flags.append(f"keyword_stuffing: {advanced_ai_skills} advanced AI skills, {ai_career_evidence} career evidence")
    
    # Determine if honeypot based on flag count
    is_honeypot = len(flags) >= 2
    
    return is_honeypot, flags
