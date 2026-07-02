"""
Multi-Dimensional Scoring Engine — computes composite candidate scores.
"""
from src.config import WEIGHTS


def compute_skill_match_score(skill_features: dict) -> float:
    """Compute skill match dimension score (0-1)."""
    # Must-have skills are critical
    must_have_normalized = min(skill_features['must_have_score'] / 6, 1.0)  # Max ~6 must-haves
    nice_to_have_normalized = min(skill_features['nice_to_have_score'] / 8, 1.0)  # Max ~8 nice-to-haves
    python_score = skill_features['python_proficiency']
    assessment_score = skill_features['skill_assessment_relevance']
    
    return (
        0.45 * must_have_normalized +
        0.25 * nice_to_have_normalized +
        0.15 * python_score +
        0.15 * assessment_score
    )


def compute_career_score(career_features: dict) -> float:
    """Compute career experience dimension score (0-1)."""
    return (
        0.25 * career_features['production_ml_score'] +
        0.25 * career_features['retrieval_ranking_score'] +
        0.15 * career_features['experience_fit_score'] +
        0.15 * career_features['product_company_ratio'] +
        0.10 * career_features['current_role_relevance'] +
        0.05 * career_features['career_progression_score'] +
        0.05 * (1.0 - career_features['job_hopping_penalty'])  # Penalize hoppers
    )


def compute_career_description_score(career_features: dict) -> float:
    """Score based on career description content matching JD."""
    # This heavily rewards candidates whose descriptions show real retrieval/ranking work
    return (
        0.50 * career_features['retrieval_ranking_score'] +
        0.50 * career_features['production_ml_score']
    )


def compute_education_score(edu_features: dict) -> float:
    """Compute education dimension score (0-1)."""
    return (
        0.40 * edu_features['institution_tier'] +
        0.40 * edu_features['field_relevance'] +
        0.20 * edu_features['has_advanced_degree']
    )


def compute_behavioral_score(beh_features: dict) -> float:
    """Compute behavioral reachability dimension score (0-1)."""
    return (
        0.20 * beh_features['open_to_work'] +
        0.20 * beh_features['response_rate'] +
        0.10 * beh_features['response_speed'] +
        0.10 * beh_features['recency'] +
        0.10 * beh_features['notice_score'] +
        0.10 * beh_features['interview_completion_rate'] +
        0.05 * beh_features['trust_score'] +
        0.05 * beh_features['location_score'] +
        0.05 * beh_features['work_mode_score'] +
        0.05 * beh_features['offer_acceptance_rate']
    )


def compute_engagement_score(beh_features: dict) -> float:
    """Compute platform engagement dimension score (0-1)."""
    return (
        0.40 * beh_features['market_signal'] +
        0.30 * beh_features['engagement_score'] +
        0.30 * beh_features['trust_score']
    )


def compute_composite_score(features: dict) -> float:
    """Compute the final weighted composite score.
    
    Args:
        features: dict with keys 'skill', 'career', 'education', 'behavioral'
        
    Returns:
        float: composite score (0-1)
    """
    skill_score = compute_skill_match_score(features['skill'])
    career_score = compute_career_score(features['career'])
    career_desc_score = compute_career_description_score(features['career'])
    education_score = compute_education_score(features['education'])
    behavioral_score = compute_behavioral_score(features['behavioral'])
    engagement_score = compute_engagement_score(features['behavioral'])
    github_score = features['behavioral']['github_score']
    
    composite = (
        WEIGHTS['skill_match'] * skill_score +
        WEIGHTS['career_experience'] * career_score +
        WEIGHTS['career_description_match'] * career_desc_score +
        WEIGHTS['education'] * education_score +
        WEIGHTS['behavioral_reachability'] * behavioral_score +
        WEIGHTS['engagement'] * engagement_score +
        WEIGHTS['github'] * github_score
    )
    
    return composite


def compute_dimension_scores(features: dict) -> dict:
    """Compute all individual dimension scores for reasoning."""
    return {
        'skill_match': compute_skill_match_score(features['skill']),
        'career': compute_career_score(features['career']),
        'career_description': compute_career_description_score(features['career']),
        'education': compute_education_score(features['education']),
        'behavioral': compute_behavioral_score(features['behavioral']),
        'engagement': compute_engagement_score(features['behavioral']),
        'github': features['behavioral']['github_score'],
    }
