def explain_career_intelligence(profile):

    intelligence = profile.get("career_intelligence", {})

    dimensions = intelligence.get("dimensions", {})

    explanations = {}

    # --------------------------------
    # 1. Technical Skills
    # --------------------------------

    skill_evidence = profile.get(
        "classified_skill_evidence", {}
    )

    skill_score = dimensions.get(
        "technical_skills", {}
    ).get("score")

    if skill_score is not None:

        total_skills = len(skill_evidence)

        practical_skills = 0
        professional_skills = 0
        academic_skills = 0

        for items in skill_evidence.values():

            strengths = [
                item.get("signal_strength", "unclear")
                for item in items
            ]

            if "professional" in strengths:
                professional_skills += 1

            elif "practical" in strengths:
                practical_skills += 1

            elif "academic" in strengths:
                academic_skills += 1

        strengths = []

        if professional_skills:
            strengths.append(
                f"{professional_skills} skills have professional evidence."
            )

        if practical_skills:
            strengths.append(
                f"{practical_skills} skills have practical evidence."
            )

        if academic_skills:
            strengths.append(
                f"{academic_skills} skills have academic evidence."
            )

        improvements = []

        if total_skills == 0:
            improvements.append(
                "Add technical skills with supporting evidence."
            )

        if not professional_skills:
            improvements.append(
                "Include professional examples demonstrating technical skills."
            )

        if not practical_skills:
            improvements.append(
                "Add projects demonstrating practical application of skills."
            )

        explanations["technical_skills"] = {
            "score": skill_score,
            "evidence_summary": {
                "total_skills": total_skills,
                "professional_skills": professional_skills,
                "practical_skills": practical_skills,
                "academic_skills": academic_skills
            },
            "strengths": strengths,
            "improvements": improvements
        }

    else:

        explanations["technical_skills"] = {
            "score": None,
            "strengths": [],
            "improvements": [
                "Add technical skills and supporting evidence."
            ],
            "status": "Not assessed"
        }

    # --------------------------------
    # 2. Professional Experience
    # --------------------------------

    experience = profile.get(
        "professional_experience", {}
    ).get("records", [])

    experience_score = dimensions.get(
        "professional_experience", {}
    ).get("score")

    if experience_score is not None:

        total_achievements = sum(
            len(record.get("achievements", []))
            for record in experience
        )

        total_responsibilities = sum(
            len(record.get("responsibilities", []))
            for record in experience
        )

        explanations["professional_experience"] = {
            "score": experience_score,
            "evidence_summary": {
                "total_roles": len(experience),
                "total_responsibilities": total_responsibilities,
                "total_achievements": total_achievements
            },
            "strengths": [
                f"Resume contains {len(experience)} professional experience records."
            ],
            "improvements": (
                []
                if total_responsibilities and total_achievements
                else [
                    "Add detailed responsibilities and measurable achievements."
                ]
            )
        }

    else:

        explanations["professional_experience"] = {
            "score": None,
            "strengths": [],
            "improvements": [
                "Add internship, employment, or relevant professional experience if available."
            ],
            "status": "Not assessed"
        }

    # --------------------------------
    # 3. Projects
    # --------------------------------

    projects = profile.get("projects", [])

    project_score = dimensions.get(
        "projects", {}
    ).get("score")

    if project_score is not None:

        projects_with_technologies = sum(
            1 for project in projects
            if project.get("technologies")
        )

        explanations["projects"] = {
            "score": project_score,
            "evidence_summary": {
                "total_projects": len(projects),
                "projects_with_technologies": projects_with_technologies
            },
            "strengths": [
                f"{len(projects)} projects were identified."
            ],
            "improvements": (
                []
                if projects_with_technologies == len(projects)
                else [
                    "Mention technologies used in each project."
                ]
            )
        }

    else:

        explanations["projects"] = {
            "score": None,
            "strengths": [],
            "improvements": [
                "Add relevant projects with descriptions and technologies."
            ],
            "status": "Not assessed"
        }

    # --------------------------------
    # 4. Achievements
    # --------------------------------

    achievement_score = dimensions.get(
        "achievements", {}
    ).get("score")

    if achievement_score is not None:

        achievements = []

        quantified = 0

        for record in experience:

            achievements.extend(
                record.get("achievements", [])
            )

            for item in record.get(
                "achievement_metrics", []
            ):

                if item.get("metrics"):
                    quantified += 1

        explanations["achievements"] = {
            "score": achievement_score,
            "evidence_summary": {
                "total_achievements": len(achievements),
                "quantified_achievements": quantified
            },
            "strengths": [
                f"{len(achievements)} achievements were identified."
            ],
            "improvements": (
                []
                if quantified == len(achievements)
                else [
                    "Add measurable results wherever accurate, such as percentages, time saved, or users supported."
                ]
            )
        }

    else:

        explanations["achievements"] = {
            "score": None,
            "strengths": [],
            "improvements": [
                "Include specific accomplishments and measurable results where available."
            ],
            "status": "Not assessed"
        }

    # --------------------------------
    # 5. Education
    # --------------------------------

    education = profile.get("education", [])

    education_score = dimensions.get(
        "education", {}
    ).get("score")

    if education_score is not None:

        explanations["education"] = {
            "score": education_score,
            "evidence_summary": {
                "total_records": len(education)
            },
            "strengths": [
                f"{len(education)} education records were identified."
            ],
            "improvements": []
        }

    else:

        explanations["education"] = {
            "score": None,
            "strengths": [],
            "improvements": [
                "Add relevant educational qualifications if available."
            ],
            "status": "Not assessed"
        }

    # --------------------------------
    # 6. Career Progression
    # --------------------------------

    progression = profile.get(
        "career_progression", {}
    ).get("summary", {})

    progression_score = dimensions.get(
        "career_progression", {}
    ).get("score")

    if progression_score is not None:

        promotions = progression.get(
            "promotion_signals", 0
        )

        leadership = progression.get(
            "leadership_growth_signals", 0
        )

        explanations["career_progression"] = {
            "score": progression_score,
            "evidence_summary": {
                "total_roles": progression.get("total_roles", 0),
                "promotion_signals": promotions,
                "leadership_growth_signals": leadership
            },
            "strengths": [],
            "improvements": (
                []
                if promotions or leadership
                else [
                    "Provide clearer evidence of increasing responsibilities or career development, if applicable."
                ]
            )
        }

        if promotions:
            explanations["career_progression"]["strengths"].append(
                f"{promotions} seniority increase signals detected."
            )

        if leadership:
            explanations["career_progression"]["strengths"].append(
                f"{leadership} leadership growth signals detected."
            )

    else:

        explanations["career_progression"] = {
            "score": None,
            "strengths": [],
            "improvements": [
                "More career history is needed to assess progression."
            ],
            "status": "Not assessed"
        }

    # --------------------------------
    # Overall Explanation
    # --------------------------------

    assessed_dimensions = sum(
        1 for item in dimensions.values()
        if item.get("score") is not None
    )

    return {
        "overall_score": intelligence.get("score"),
        "category": intelligence.get("category"),
        "assessment_coverage": intelligence.get("coverage", 0),
        "assessed_dimensions": assessed_dimensions,
        "total_dimensions": len(dimensions),
        "dimension_explanations": explanations,
        "limitations": [
            "Scores reflect information extracted from the resume, not verified candidate ability.",
            "Missing information does not necessarily indicate a lack of ability.",
            "Career progression signals are heuristic and do not confirm official promotions."
        ]
    }