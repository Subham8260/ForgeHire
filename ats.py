def ats_score(similarity, matched_skills, missing_skills, resume_length, role):
    score = 0

    # Similarity contribution (max 40)
    score += similarity * 0.4

    # Matched skills bonus (max 30 — capped at 6 skills)
    score += min(len(matched_skills) * 5, 30)

    # Missing skills penalty (max -15)
    score -= min(len(missing_skills) * 3, 15)

    # Resume length bonus
    if resume_length > 300:
        score += 10
    if resume_length > 600:
        score += 5

    # Role specificity bonus (only for known specific roles, not generic)
    generic_roles = ["Software Developer", "General"]
    if role not in generic_roles:
        score += 5

    return round(max(min(score, 100), 0), 2)

def ats_meter(score):
    if score >= 80:
        return "🟢🟢🟢🟢🟢 Excellent ATS Match"
    elif score >= 60:
        return "🟡🟡🟡🟡⚪ Good ATS Match"
    elif score >= 40:
        return "🟠🟠🟠⚪⚪ Average ATS Match"
    elif score >= 20:
        return "🔴🔴🔴⚪⚪ Poor ATS Match"
    else:
        return "🔴🔴⚪⚪⚪ Very Poor ATS Match — Resume needs significant improvement"