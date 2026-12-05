"""Extract project records from parsed resume sections."""
import re
from skill_extractor import extract_skills

ACTION_START_PATTERN = re.compile(
    r"^(?:develop(?:ed|ing)?|build(?:ing)?|built|creat(?:ed|ing)|"
    r"implement(?:ed|ing)|design(?:ed|ing)|deploy(?:ed|ing)|"
    r"us(?:ed|ing)|work(?:ed|ing)|integrat(?:ed|ing)|"
    r"automat(?:ed|ing)|optimiz(?:ed|ing)|manag(?:ed|ing)|"
    r"maintain(?:ed|ing)|construct(?:ed|ing)|establish(?:ed|ing)|"
    r"engineer(?:ed|ing)|programm(?:ed|ing)|"
    r"leverag(?:ed|ing)|creat(?:e|es)|support(?:ed|ing))\b",
    re.IGNORECASE,
)


def finalize_project(project):
    if project is None:
        return None

    description_text = " ".join(project["description"])
    project["technologies"] = extract_skills(description_text)
    project["description"] = list(project["description"])
    return project


def _new_project(name, description=None, title_provided=True):
    return {
        "project_name": name,
        "title_provided": title_provided,
        "description": list(description or []),
        "technologies": [],
    }


def _looks_like_title(line):
    """Conservative title detection; avoid treating action statements as titles."""
    if line.endswith((".", ";", ",")):
        return False
    if ACTION_START_PATTERN.match(line):
        return False
    if len(line.split()) > 10:
        return False
    # A short label-like line is treated as a title. Longer prose is not.
    return True


def extract_projects(resume_sections):
    project_lines = resume_sections.get("projects", [])
    projects = []
    current_project = None
    unassigned_description = []

    for raw_line in project_lines:
        line = raw_line.strip()
        if not line:
            continue

        if _looks_like_title(line):
            if unassigned_description:
                projects.append(finalize_project(_new_project(
                    "Project (title not specified)",
                    unassigned_description,
                    title_provided=False,
                )))
                unassigned_description = []

            if current_project:
                projects.append(finalize_project(current_project))

            current_project = _new_project(line)
            continue

        if current_project:
            current_project["description"].append(line)
        else:
            # Preserve useful project descriptions even when the resume omits
            # a separate project title.
            unassigned_description.append(line)

    if current_project:
        projects.append(finalize_project(current_project))

    if unassigned_description:
        projects.append(finalize_project(_new_project(
            "Project (title not specified)",
            unassigned_description,
            title_provided=False,
        )))

    return projects
