"""
Behavioral Multiplier — adjusts base score by hireability factors.
A perfect-on-paper candidate who can't be reached/hired gets downweighted.
"""
from datetime import datetime
from src.config import NOTICE_PERIOD_MULTIPLIERS, REFERENCE_DATE


def compute_hireability_multiplier(candidate: dict) -> float:
    """Compute a multiplicative adjustment based on practical hireability.
    
    Args:
        candidate: Full candidate profile dict
        
    Returns:
        float: multiplier (typically 0.5 - 1.3)
    """
    signals = candidate.get('redrob_signals', {})
    multiplier = 1.0
    
    # 1. Open to work flag
    if signals.get('open_to_work_flag', False):
        multiplier *= 1.10
    else:
        multiplier *= 0.85
    
    # 2. Recruiter response rate
    response_rate = signals.get('recruiter_response_rate', 0.5)
    if response_rate >= 0.8:
        multiplier *= 1.08
    elif response_rate >= 0.5:
        multiplier *= 1.0
    elif response_rate >= 0.2:
        multiplier *= 0.90
    else:
        multiplier *= 0.75  # Very low response = practically unavailable
    
    # 3. Notice period
    notice_days = signals.get('notice_period_days', 90)
    for threshold in sorted(NOTICE_PERIOD_MULTIPLIERS.keys()):
        if notice_days <= threshold:
            multiplier *= NOTICE_PERIOD_MULTIPLIERS[threshold]
            break
    else:
        multiplier *= 0.80  # >180 days
    
    # 4. Last active recency
    last_active = signals.get('last_active_date', '')
    try:
        last_date = datetime.strptime(last_active, '%Y-%m-%d').date()
        days_inactive = (REFERENCE_DATE - last_date).days
        if days_inactive <= 7:
            multiplier *= 1.05
        elif days_inactive <= 30:
            multiplier *= 1.0
        elif days_inactive <= 90:
            multiplier *= 0.95
        elif days_inactive <= 180:
            multiplier *= 0.85
        else:
            multiplier *= 0.70  # >6 months inactive
    except (ValueError, TypeError):
        multiplier *= 0.85  # Unknown activity
    
    # 5. Interview completion rate
    interview_rate = signals.get('interview_completion_rate', 0.5)
    if interview_rate >= 0.8:
        multiplier *= 1.05
    elif interview_rate < 0.5:
        multiplier *= 0.88
    
    # 6. Location/country preference
    profile = candidate.get('profile', {})
    country = (profile.get('country', '') or '').lower()
    if country != 'india':
        if not signals.get('willing_to_relocate', False):
            multiplier *= 0.70  # Non-India, won't relocate
        else:
            multiplier *= 0.85  # Non-India, willing to relocate
    
    return max(0.3, min(1.5, multiplier))  # Clamp to reasonable range
