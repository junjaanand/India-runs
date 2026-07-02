"""
Hard-Filter Coarse Screening — applies JD disqualifiers to reduce candidate pool.
Reduces 100K candidates → ~5-15K relevant candidates.
"""
from src.config import (
    JD_EXP_HARD_MIN, JD_EXP_HARD_MAX,
    CONSULTING_COMPANIES, NON_RELEVANT_TITLES, RELEVANT_TITLES
)


def is_relevant_title(title: str) -> bool:
    """Check if the candidate's title indicates technical/engineering relevance."""
    title_lower = title.lower().strip()
    
    # Explicitly non-relevant
    for non_rel in NON_RELEVANT_TITLES:
        if non_rel in title_lower:
            return False
    
    # Explicitly relevant
    for rel in RELEVANT_TITLES:
        if rel in title_lower:
            return True
    
    # Generic titles that could be relevant
    generic_tech = ['engineer', 'developer', 'programmer', 'analyst', 'scientist',
                    'architect', 'lead', 'manager']
    if any(g in title_lower for g in generic_tech):
        return True
    
    return False


def is_consulting_only_career(career_history: list[dict]) -> bool:
    """Check if entire career has been at consulting/services companies."""
    if not career_history:
        return False
    
    for job in career_history:
        company = (job.get('company', '') or '').lower().strip()
        is_consulting = any(c in company for c in CONSULTING_COMPANIES)
        if not is_consulting:
            return False
    
    return True


def passes_experience_filter(years_of_experience: float) -> bool:
    """Check if experience is within acceptable range."""
    return JD_EXP_HARD_MIN <= years_of_experience <= JD_EXP_HARD_MAX


def has_any_tech_signal(candidate: dict) -> bool:
    """Check if the candidate has ANY technical/engineering signal."""
    # Check skills
    skills = candidate.get('skills', [])
    tech_skill_keywords = [
        'python', 'java', 'javascript', 'go', 'rust', 'c++', 'c#', 'ruby',
        'sql', 'react', 'angular', 'node', 'django', 'flask', 'spring',
        'aws', 'gcp', 'azure', 'docker', 'kubernetes',
        'machine learning', 'deep learning', 'nlp', 'ai', 'data',
        'algorithm', 'api', 'microservice', 'database', 'git',
        'tensorflow', 'pytorch', 'spark', 'hadoop', 'kafka',
        'linux', 'bash', 'shell', 'devops', 'ci/cd',
    ]
    for skill in skills:
        name_lower = skill.get('name', '').lower()
        if any(kw in name_lower for kw in tech_skill_keywords):
            return True
    
    # Check career descriptions
    for job in candidate.get('career_history', []):
        desc = (job.get('description', '') or '').lower()
        if any(kw in desc for kw in ['code', 'software', 'develop', 'engineer', 'program',
                                      'deploy', 'system', 'architecture', 'technical',
                                      'algorithm', 'model', 'data', 'api', 'database']):
            return True
    
    return False


def apply_hard_filters(candidate: dict) -> tuple[bool, str]:
    """Apply all hard filters to a candidate.
    
    Args:
        candidate: Full candidate profile dict
        
    Returns:
        (passes_all_filters, rejection_reason_if_any)
    """
    profile = candidate.get('profile', {})
    career = candidate.get('career_history', [])
    
    # 1. Experience range
    yoe = profile.get('years_of_experience', 0)
    if not passes_experience_filter(yoe):
        return False, f"experience_out_of_range({yoe})"
    
    # 2. Title relevance
    title = profile.get('current_title', '')
    if not is_relevant_title(title):
        # Double-check: maybe career history has relevant roles
        has_relevant_career = False
        for job in career:
            if is_relevant_title(job.get('title', '')):
                has_relevant_career = True
                break
        if not has_relevant_career:
            return False, f"non_relevant_title({title})"
    
    # 3. Consulting-only career
    if is_consulting_only_career(career):
        return False, "consulting_only_career"
    
    # 4. Must have some tech signal
    if not has_any_tech_signal(candidate):
        return False, "no_tech_signal"
    
    return True, ""
