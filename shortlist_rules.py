#!/usr/bin/env python3
"""
Shortlist Rules Module
Defines and evaluates shortlisting criteria for contractor applicants.
"""

import json

# Tier-1 companies
TIER_1_COMPANIES = {
    'google', 'meta', 'openai', 'amazon', 'apple', 'microsoft', 'netflix',
    'facebook', 'twitter', 'uber', 'airbnb', 'stripe', 'palantir',
    'spacex', 'tesla', 'nvidia', 'oracle', 'salesforce', 'ibm'
}

# Eligible countries
ELIGIBLE_COUNTRIES = {
    'us', 'usa', 'united states', 'united states of america',
    'canada', 'ca',
    'uk', 'united kingdom', 'england', 'scotland', 'wales',
    'germany', 'de',
    'india', 'in'
}

def normalize_string(s):
    """Normalize string for comparison."""
    return s.lower().strip() if s else ""

def is_tier_1_company(company):
    """Check if company is tier-1."""
    if not company:
        return False
    company_lower = normalize_string(company)
    return any(tier in company_lower for tier in TIER_1_COMPANIES)

def parse_date(date_str):
    """Parse date string to year."""
    if not date_str:
        return None
    # Handle various date formats
    try:
        if isinstance(date_str, str):
            parts = date_str.split('-')
            if len(parts) >= 1:
                return int(parts[0])
        return int(date_str)
    except:
        return None

def calculate_years_of_experience(experience):
    """Calculate total years of experience."""
    if not experience or not isinstance(experience, list):
        return 0
    
    years = 0
    for exp in experience:
        start_year = parse_date(exp.get('Start Date'))
        end_year = parse_date(exp.get('End Date'))
        current_year = parse_date('2024')  # Current year
        
        if start_year:
            end_year = end_year if end_year else current_year
            if end_year:
                years += max(0, end_year - start_year)
    
    return years

def evaluate_experience(experience):
    """
    Evaluate experience criterion.
    Returns (passed: bool, reason: str)
    """
    years = calculate_years_of_experience(experience)
    
    # Check for tier-1 companies
    tier_1_worked = False
    for exp in (experience or []):
        if is_tier_1_company(exp.get('Company')):
            tier_1_worked = True
            break
    
    if years >= 4 or tier_1_worked:
        if tier_1_worked and years >= 4:
            return True, f"Has {years} years experience and worked at tier-1 company"
        elif tier_1_worked:
            return True, "Worked at tier-1 company"
        else:
            return True, f"Has {years} years of experience"
    
    return False, f"Only {years} years experience (need 4+) and no tier-1 company"

def evaluate_compensation(salary_data):
    """
    Evaluate compensation criterion.
    Returns (passed: bool, reason: str)
    """
    if not salary_data:
        return False, "No salary data provided"
    
    preferred_rate = salary_data.get('Preferred Rate', 0)
    currency = normalize_string(salary_data.get('Currency', ''))
    availability = salary_data.get('Availability', 0)
    
    # Convert to USD if needed
    rate_usd = preferred_rate
    if currency == 'eur':
        rate_usd *= 1.08
    elif currency == 'gbp':
        rate_usd *= 1.27
    elif currency == 'inr':
        rate_usd *= 0.012
    elif currency == 'cad':
        rate_usd *= 0.74
    
    checks = []
    if rate_usd <= 100:
        checks.append(f"Rate OK (${rate_usd:.2f}/hr)")
    else:
        checks.append(f"Rate too high (${rate_usd:.2f}/hr, max $100)")
    
    if availability >= 20:
        checks.append(f"Availability OK ({availability} hrs/wk)")
    else:
        checks.append(f"Availability low ({availability} hrs/wk, need 20+)")
    
    passed = rate_usd <= 100 and availability >= 20
    
    return passed, "; ".join(checks)

def evaluate_location(personal_data):
    """
    Evaluate location criterion.
    Returns (passed: bool, reason: str)
    """
    if not personal_data:
        return False, "No location data provided"
    
    location = normalize_string(personal_data.get('Location', ''))
    
    # Check if location contains eligible country
    for country in ELIGIBLE_COUNTRIES:
        if country in location:
            return True, f"Location eligible: {location}"
    
    return False, f"Location not eligible: {location}"

def evaluate_all(compressed_json):
    """
    Evaluate all shortlisting criteria.
    
    Args:
        compressed_json: JSON string or dict with applicant data
        
    Returns:
        dict: {
            'shortlisted': bool,
            'score_reason': str,
            'details': {
                'experience': (passed, reason),
                'compensation': (passed, reason),
                'location': (passed, reason)
            }
        }
    """
    # Parse JSON if string
    if isinstance(compressed_json, str):
        data = json.loads(compressed_json)
    else:
        data = compressed_json
    
    # Evaluate each criterion
    experience_result = evaluate_experience(data.get('experience', []))
    compensation_result = evaluate_compensation(data.get('salary', {}))
    location_result = evaluate_location(data.get('personal', {}))
    
    details = {
        'experience': experience_result,
        'compensation': compensation_result,
        'location': location_result
    }
    
    # All must pass
    shortlisted = all(r[0] for r in details.values())
    
    # Build score reason
    passed = [name for name, (ok, _) in details.items() if ok]
    failed = [name for name, (ok, _) in details.items() if not ok]
    
    reason_parts = []
    if passed:
        reason_parts.append(f"PASSED: {', '.join(passed)}")
    if failed:
        reason_parts.append(f"FAILED: {', '.join(failed)}")
    
    score_reason = " | ".join(reason_parts)
    
    # Add detailed reasons
    for criterion, (passed, msg) in details.items():
        score_reason += f"\n  - {criterion.capitalize()}: {msg}"
    
    return {
        'shortlisted': shortlisted,
        'score_reason': score_reason,
        'details': details
    }

if __name__ == '__main__':
    # Test with sample data
    sample_json = {
        "applicant_id": 1,
        "personal": {"Location": "New York, USA"},
        "experience": [
            {"Company": "Google", "Title": "SWE", "Start Date": "2020-01", "End Date": "2024-01"}
        ],
        "salary": {"Preferred Rate": 80, "Currency": "USD", "Availability": 25}
    }
    
    result = evaluate_all(sample_json)
    print("Shortlisting Result:")
    print(f"Shortlisted: {result['shortlisted']}")
    print(f"\nReason:\n{result['score_reason']}")
