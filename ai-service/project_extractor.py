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
    r"leverag(?:ed|ing)|support(?:ed|ing))\b",
    re.IGNORECASE,
)


def clean_project_line(raw_line):
    """Remove OCR bullet characters and normalize whitespace."""
    line = str(raw_line).strip()

    if not line:
        return ""

    # Preserve technology lines beginning with a pipe.
    if line.startswith("|"):
        return line

    # Remove OCR bullets, corrupted bullet symbols and other
    # non-alphanumeric characters at the beginning.
    line = re.sub(r"^[^\w]+", "", line, flags=re.UNICODE).strip()

    return line


def _looks_like_technology_line(line):
    """Identify standalone technology-stack lines."""
    return line.startswith("|")


def _split_project_title_and_stack(line):
    """Separate an inline project title from its technology stack."""
    if "|" not in line:
        return line.strip(), []

    title, stack = line.split("|", 1)

    technologies = extract_skills(stack.strip()) if stack.strip() else []

    return title.strip(), technologies


def _looks_like_title(line):
    """Identify project headings, including headings with technology stacks."""
    if not line:
        return False

    # An inline technology stack does not make the project title too long.
    if "|" in line:
        title = line.split("|", 1)[0].strip()
        return bool(title) and not ACTION_START_PATTERN.match(title)

    if ACTION_START_PATTERN.match(line):
        return False

    if _looks_like_technology_line(line):
        return False

    if line.endswith((".", ";", ",", ":")):
        return False

    if len(line.split()) > 10:
        return False

    return True


def _new_project(name, description=None, title_provided=True):
    return {
        "project_name": name,
        "title_provided": title_provided,
        "description": list(description or []),
        "technologies": [],
    }


def finalize_project(project):
    """Extract technologies and prepare a consistent project record."""
    if project is None:
        return None

    description_text = " ".join(project["description"])
    detected_technologies = extract_skills(description_text)

    combined = list(project["technologies"])

    for technology in detected_technologies:
        if technology not in combined:
            combined.append(technology)

    project["technologies"] = combined

    return project


def extract_projects(resume_sections):
    """Extract project records while handling OCR bullets and wrapped lines."""

    project_lines = resume_sections.get("projects", [])

    projects = []
    current_project = None
    unassigned_description = []

    for raw_line in project_lines:

        line = clean_project_line(raw_line)

        if not line:
            continue

        # Standalone technology-stack lines belong to the current project.
        if _looks_like_technology_line(line):

            if current_project:
                _, technologies = _split_project_title_and_stack(line)

                for technology in technologies:
                    if technology not in current_project["technologies"]:
                        current_project["technologies"].append(technology)

            continue

        # A project heading starts a new project record.
        if _looks_like_title(line):

            if unassigned_description:
                projects.append(
                    finalize_project(
                        _new_project(
                            "Project (title not specified)",
                            unassigned_description,
                            title_provided=False,
                        )
                    )
                )
                unassigned_description = []

            if current_project:
                projects.append(finalize_project(current_project))

            title, technologies = _split_project_title_and_stack(line)

            current_project = _new_project(title)
            current_project["technologies"] = technologies

            continue

        # Keep separate action-led bullets separate.
        # Join continuation lines belonging to the previous bullet.
        if current_project:

            if ACTION_START_PATTERN.match(line):
                current_project["description"].append(line)

            elif current_project["description"]:
                current_project["description"][-1] += " " + line

            else:
                current_project["description"].append(line)

        else:
            unassigned_description.append(line)

    # Finalize the last project.
    if current_project:
        projects.append(finalize_project(current_project))

    if unassigned_description:
        projects.append(
            finalize_project(
                _new_project(
                    "Project (title not specified)",
                    unassigned_description,
                    title_provided=False,
                )
            )
        )

    return projects
