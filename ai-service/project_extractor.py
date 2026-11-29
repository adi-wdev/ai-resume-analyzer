import re
from skill_extractor import extract_skills


def finalize_project(project):

    if project is None:
        return None

    # Extract technologies from descriptions only.
    description_text = " ".join(project["description"])

    project["technologies"] = extract_skills(description_text)

    return project


def extract_projects(resume_sections):

    project_lines = resume_sections.get("projects", [])

    projects = []
    current_project = None

    for line in project_lines:

        cleaned_line = line.strip()

        if not cleaned_line:
            continue

        # Detect likely project titles.
        is_title = (
            not cleaned_line.endswith(".")
            and len(cleaned_line.split()) <= 10
            and not re.match(
                r"^(developed|built|created|implemented|designed|deployed|used|worked)\b",
                cleaned_line,
                re.IGNORECASE
            )
        )

        if is_title:

            if current_project:
                projects.append(finalize_project(current_project))

            current_project = {
                "project_name": cleaned_line,
                "description": [],
                "technologies": []
            }

        elif current_project:

            current_project["description"].append(cleaned_line)

    if current_project:
        projects.append(finalize_project(current_project))

    return projects