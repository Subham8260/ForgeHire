def generate_feedback(similarity, missing_skills, role):
    missing_list = list(missing_skills)

    if similarity >= 75:
        return (
            f"✅ Strong match for the {role} role! Your resume aligns well with the job requirements. "
            f"Focus on advanced projects, system design, and measurable achievements to further strengthen your profile."
        )

    if similarity >= 50:
        missing_str = ', '.join(missing_list[:3]) if missing_list else "a few key areas"
        return (
            f"🟡 Moderate alignment for the {role} role. "
            f"You are on the right track but improving skills like {missing_str} will significantly boost your profile. "
            f"Consider adding more relevant projects and quantifiable results to your resume."
        )

    if similarity >= 25:
        missing_str = ', '.join(missing_list[:4]) if missing_list else "core technical skills"
        return (
            f"🟠 Low alignment for the {role} role (Match: {similarity}%). "
            f"Key missing areas include: {missing_str}. "
            f"Focus on building these skills and adding relevant projects before applying."
        )

    return (
        f"🔴 Very low alignment for the {role} role (Match: {similarity}%). "
        f"Your resume needs significant improvement. "
        f"Strengthen core skills, restructure your resume, add projects, "
        f"and ensure you include keywords relevant to the {role} position."
    )