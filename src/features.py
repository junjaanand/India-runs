"""
Feature Engineering — extracts scoring features from candidate profiles.
Converts raw profile data into numerical features for the scorer.
"""
import re
from datetime import datetime, date
from src.config import (
    MUST_HAVE_SKILLS, NICE_TO_HAVE_SKILLS,
    PRODUCTION_ML_KEYWORDS, RETRIEVAL_RANKING_KEYWORDS,
    TIER_SCORES, RELEVANT_FIELDS, ADVANCED_DEGREES,
    PREFERRED_LOCATIONS, REFERENCE_DATE,
    JD_EXP_RANGE
)


def _normalize(value: float, min_val: float, max_val: float) -> float:
    """Normalize a value to 0-1 range."""
    if max_val <= min_val:
        return 0.0
    return max(0.0, min(1.0, (value - min_val) / (max_val - min_val)))


def extract_skill_features(candidate: dict) -> dict:
    """Extract skill-match features.
    
    Returns dict with:
        - must_have_count: number of must-have skills matched
        - must_have_score: weighted score considering proficiency
        - nice_to_have_count: number of nice-to-have skills matched
        - nice_to_have_score: weighted score
        - total_skills: total skill count
        - avg_proficiency: average proficiency level
        - skill_assessment_relevance: score from platform assessments on relevant skills
        - python_proficiency: specific Python proficiency score
    """
    skills = candidate.get('skills', [])
    signals = candidate.get('redrob_signals', {})
    assessments = signals.get('skill_assessment_scores', {})
    
    proficiency_weights = {'beginner': 0.25, 'intermediate': 0.50, 'advanced': 0.75, 'expert': 1.0}
    
    must_have_count = 0
    must_have_score = 0.0
    nice_to_have_count = 0
    nice_to_have_score = 0.0
    total_proficiency = 0.0
    python_proficiency = 0.0
    
    for skill in skills:
        name_lower = skill.get('name', '').lower().strip()
        prof = skill.get('proficiency', 'beginner')
        prof_weight = proficiency_weights.get(prof, 0.25)
        endorsements = skill.get('endorsements', 0)
        duration = skill.get('duration_months', 0)
        
        total_proficiency += prof_weight
        
        # Endorsement bonus (normalized)
        endorsement_bonus = min(endorsements / 50, 0.3)
        # Duration bonus
        duration_bonus = min(duration / 60, 0.2) if duration > 0 else 0
        
        skill_value = prof_weight + endorsement_bonus + duration_bonus
        
        # Check against must-have skills
        if any(must in name_lower or name_lower in must for must in MUST_HAVE_SKILLS):
            must_have_count += 1
            must_have_score += skill_value
        
        # Check against nice-to-have skills
        if any(nice in name_lower or name_lower in nice for nice in NICE_TO_HAVE_SKILLS):
            nice_to_have_count += 1
            nice_to_have_score += skill_value
        
        # Python specifically
        if 'python' in name_lower:
            python_proficiency = prof_weight
    
    # Platform assessment scores for relevant skills
    relevant_assessment_scores = []
    all_relevant_skills = MUST_HAVE_SKILLS | NICE_TO_HAVE_SKILLS
    for assessed_skill, score in assessments.items():
        if any(rel in assessed_skill.lower() for rel in all_relevant_skills):
            relevant_assessment_scores.append(score)
    
    skill_assessment_relevance = (
        sum(relevant_assessment_scores) / len(relevant_assessment_scores) / 100
        if relevant_assessment_scores else 0.0
    )
    
    avg_proficiency = total_proficiency / len(skills) if skills else 0.0
    
    return {
        'must_have_count': must_have_count,
        'must_have_score': must_have_score,
        'nice_to_have_count': nice_to_have_count,
        'nice_to_have_score': nice_to_have_score,
        'total_skills': len(skills),
        'avg_proficiency': avg_proficiency,
        'skill_assessment_relevance': skill_assessment_relevance,
        'python_proficiency': python_proficiency,
    }


def extract_career_features(candidate: dict) -> dict:
    """Extract career-match features.
    
    Returns dict with:
        - production_ml_score: evidence of production ML deployment
        - retrieval_ranking_score: evidence of retrieval/ranking/search work
        - product_company_ratio: fraction of career at product companies
        - career_progression_score: logical title progression
        - job_hopping_penalty: count of short stints
        - years_of_experience: total years
        - experience_fit_score: how well YoE matches JD range
        - current_role_relevance: is current role relevant?
    """
    profile = candidate.get('profile', {})
    career = candidate.get('career_history', [])
    
    yoe = profile.get('years_of_experience', 0)
    
    # Experience fit (bell curve around ideal range)
    ideal_min, ideal_max = JD_EXP_RANGE
    if ideal_min <= yoe <= ideal_max:
        experience_fit = 1.0
    elif yoe < ideal_min:
        experience_fit = max(0.0, 1.0 - (ideal_min - yoe) / ideal_min)
    else:
        experience_fit = max(0.0, 1.0 - (yoe - ideal_max) / 10)
    
    # Analyze career descriptions
    production_ml_evidence = 0
    retrieval_ranking_evidence = 0
    total_descriptions = 0
    job_hop_count = 0
    product_company_count = 0
    
    from src.config import CONSULTING_COMPANIES
    
    for job in career:
        desc = (job.get('description', '') or '').lower()
        company = (job.get('company', '') or '').lower()
        duration = job.get('duration_months', 0)
        total_descriptions += 1
        
        # Production ML evidence
        prod_hits = sum(1 for kw in PRODUCTION_ML_KEYWORDS if kw.lower() in desc)
        production_ml_evidence += min(prod_hits, 5)
        
        # Retrieval/ranking evidence
        ret_hits = sum(1 for kw in RETRIEVAL_RANKING_KEYWORDS if kw.lower() in desc)
        retrieval_ranking_evidence += min(ret_hits, 5)
        
        # Job hopping (< 18 months)
        if duration > 0 and duration < 18 and not job.get('is_current', False):
            job_hop_count += 1
        
        # Product company (not consulting)
        is_consulting = any(c in company for c in CONSULTING_COMPANIES)
        if not is_consulting:
            product_company_count += 1
    
    # Normalize scores
    max_possible_prod = total_descriptions * 5 if total_descriptions > 0 else 1
    production_ml_score = min(production_ml_evidence / max(max_possible_prod, 1), 1.0)
    
    max_possible_ret = total_descriptions * 5 if total_descriptions > 0 else 1
    retrieval_ranking_score = min(retrieval_ranking_evidence / max(max_possible_ret, 1), 1.0)
    
    product_company_ratio = (
        product_company_count / total_descriptions if total_descriptions > 0 else 0.0
    )
    
    # Career progression (simple: do titles show growth?)
    titles = [j.get('title', '').lower() for j in career]
    seniority_keywords = {
        'intern': 0, 'junior': 1, 'associate': 2,
        'mid': 3, 'senior': 4, 'lead': 5, 'staff': 5,
        'principal': 6, 'director': 7, 'vp': 8, 'head': 7,
        'manager': 5, 'architect': 6, 'cto': 9,
    }
    seniority_levels = []
    for title in titles:
        level = 3  # default mid-level
        for kw, lev in seniority_keywords.items():
            if kw in title:
                level = max(level, lev)
        seniority_levels.append(level)
    
    if len(seniority_levels) >= 2:
        # Check if generally increasing
        progression = seniority_levels[-1] - seniority_levels[0]
        career_progression_score = _normalize(progression, -2, 4)
    else:
        career_progression_score = 0.5
    
    # Current role relevance
    current_title = profile.get('current_title', '').lower()
    ai_ml_titles = ['ai', 'ml', 'machine learning', 'data scientist', 'nlp',
                    'research', 'deep learning']
    current_role_relevance = 1.0 if any(t in current_title for t in ai_ml_titles) else 0.5
    if any(t in current_title for t in ['software', 'backend', 'fullstack', 'platform', 'engineer']):
        current_role_relevance = max(current_role_relevance, 0.7)
    
    return {
        'production_ml_score': production_ml_score,
        'retrieval_ranking_score': retrieval_ranking_score,
        'product_company_ratio': product_company_ratio,
        'career_progression_score': career_progression_score,
        'job_hopping_penalty': min(job_hop_count / 3, 1.0),  # Normalized
        'years_of_experience': yoe,
        'experience_fit_score': experience_fit,
        'current_role_relevance': current_role_relevance,
    }


def extract_education_features(candidate: dict) -> dict:
    """Extract education features."""
    education = candidate.get('education', [])
    
    best_tier = 0.0
    best_relevance = 0.0
    has_advanced_degree = False
    
    for edu in education:
        tier = edu.get('tier', 'unknown')
        tier_score = TIER_SCORES.get(tier, 0.3)
        best_tier = max(best_tier, tier_score)
        
        field = (edu.get('field_of_study', '') or '').lower().strip()
        if field in RELEVANT_FIELDS or any(rf in field for rf in RELEVANT_FIELDS):
            best_relevance = max(best_relevance, 1.0)
        elif any(eng in field for eng in ['engineering', 'technology', 'science']):
            best_relevance = max(best_relevance, 0.6)
        else:
            best_relevance = max(best_relevance, 0.3)
        
        degree = (edu.get('degree', '') or '').lower().strip()
        if any(adv in degree for adv in ADVANCED_DEGREES):
            has_advanced_degree = True
    
    return {
        'institution_tier': best_tier,
        'field_relevance': best_relevance,
        'has_advanced_degree': 1.0 if has_advanced_degree else 0.0,
    }


def extract_behavioral_features(candidate: dict) -> dict:
    """Extract behavioral/engagement features from redrob_signals."""
    signals = candidate.get('redrob_signals', {})
    
    # Reachability
    open_to_work = 1.0 if signals.get('open_to_work_flag', False) else 0.0
    response_rate = signals.get('recruiter_response_rate', 0.0)
    avg_response_hours = signals.get('avg_response_time_hours', 168)  # Default 1 week
    response_speed = _normalize(168 - avg_response_hours, 0, 168)  # Faster = higher
    
    # Recency
    last_active = signals.get('last_active_date', '')
    try:
        last_date = datetime.strptime(last_active, '%Y-%m-%d').date()
        days_since_active = (REFERENCE_DATE - last_date).days
        recency = _normalize(365 - days_since_active, 0, 365)  # Recent = higher
    except (ValueError, TypeError):
        recency = 0.3
    
    # Trust signals
    verified_email = 1.0 if signals.get('verified_email', False) else 0.0
    verified_phone = 1.0 if signals.get('verified_phone', False) else 0.0
    linkedin = 1.0 if signals.get('linkedin_connected', False) else 0.0
    profile_completeness = signals.get('profile_completeness_score', 0) / 100
    
    trust_score = (verified_email + verified_phone + linkedin + profile_completeness) / 4
    
    # Market signals
    search_appearances = signals.get('search_appearance_30d', 0)
    saved_by_recruiters = signals.get('saved_by_recruiters_30d', 0)
    profile_views = signals.get('profile_views_received_30d', 0)
    
    market_signal = _normalize(
        search_appearances + saved_by_recruiters * 2 + profile_views,
        0, 100
    )
    
    # Hiring readiness
    notice_days = signals.get('notice_period_days', 90)
    notice_score = _normalize(180 - notice_days, 0, 180)
    
    interview_rate = signals.get('interview_completion_rate', 0.5)
    offer_rate = signals.get('offer_acceptance_rate', -1)
    if offer_rate < 0:
        offer_rate = 0.5  # Neutral for no history
    
    # GitHub
    github = signals.get('github_activity_score', -1)
    github_score = github / 100 if github >= 0 else 0.0
    
    # Engagement (applications, connections)
    applications = signals.get('applications_submitted_30d', 0)
    connections = signals.get('connection_count', 0)
    endorsements = signals.get('endorsements_received', 0)
    
    engagement_score = _normalize(
        applications * 2 + min(connections, 500) / 500 * 10 + min(endorsements, 100) / 100 * 5,
        0, 30
    )
    
    # Location preference
    profile = candidate.get('profile', {})
    location = (profile.get('location', '') or '').lower()
    country = (profile.get('country', '') or '').lower()
    willing_to_relocate = signals.get('willing_to_relocate', False)
    
    location_score = 0.3  # Default for non-India
    if country == 'india':
        location_score = 0.7
        if any(loc in location for loc in PREFERRED_LOCATIONS):
            location_score = 1.0
    elif willing_to_relocate:
        location_score = 0.5
    
    # Work mode preference (hybrid preferred per JD)
    work_mode = signals.get('preferred_work_mode', 'onsite')
    work_mode_scores = {'hybrid': 1.0, 'flexible': 0.9, 'onsite': 0.8, 'remote': 0.6}
    work_mode_score = work_mode_scores.get(work_mode, 0.7)
    
    return {
        'open_to_work': open_to_work,
        'response_rate': response_rate,
        'response_speed': response_speed,
        'recency': recency,
        'trust_score': trust_score,
        'market_signal': market_signal,
        'notice_score': notice_score,
        'interview_completion_rate': interview_rate,
        'offer_acceptance_rate': offer_rate,
        'github_score': github_score,
        'engagement_score': engagement_score,
        'location_score': location_score,
        'work_mode_score': work_mode_score,
    }


def extract_all_features(candidate: dict) -> dict:
    """Extract all features for a candidate."""
    features = {}
    features['skill'] = extract_skill_features(candidate)
    features['career'] = extract_career_features(candidate)
    features['education'] = extract_education_features(candidate)
    features['behavioral'] = extract_behavioral_features(candidate)
    return features
