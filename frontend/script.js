const API_BASE_URL = "http://127.0.0.1:8001";

const careerForm = document.getElementById("career-form");
const resumeInput = document.getElementById("resume");
const fileNameDisplay = document.getElementById("file-name");
const resultsContainer = document.getElementById("career-results");

const MAX_FILE_SIZE = 5 * 1024 * 1024;
// ==========================================
// SUPPORTED CAREER ROLES
// ==========================================

const ROLE_DESCRIPTIONS = {

    "Backend Developer":
        "Develops server-side applications, APIs and backend systems.",

    "Frontend Developer":
        "Builds user interfaces and interactive web applications.",

    "Full Stack Developer":
        "Develops both frontend and backend components of applications.",

    "Data Analyst":
        "Analyzes data and produces actionable insights.",

    "Machine Learning Engineer":
        "Develops and deploys machine learning systems.",

    "Cloud and DevOps Engineer":
        "Builds and maintains cloud infrastructure and deployment pipelines."

};


const targetRoleInput = document.getElementById("target-role");

const roleDescription = document.getElementById("role-description");

targetRoleInput.addEventListener("change", () => {

    roleDescription.textContent =
        ROLE_DESCRIPTIONS[targetRoleInput.value] ||
        "Select a role to see what it involves.";

});

// ==========================================
// FILE SELECTION
// ==========================================

resumeInput.addEventListener("change", () => {

    const file = resumeInput.files[0];

    fileNameDisplay.textContent = file
        ? file.name
        : "No file selected";

});


// ==========================================
// FORM SUBMISSION
// ==========================================

careerForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const candidateName = document
        .getElementById("candidate-name")
        .value.trim();

    const targetRole = document
        .getElementById("target-role")
        .value.trim();

    const resumeFile = resumeInput.files[0];

    if (!resumeFile) {
        showError("Please select your resume PDF.");
        return;
    }

    if (!resumeFile.name.toLowerCase().endsWith(".pdf")) {
        showError("Only PDF resumes are supported.");
        return;
    }

    if (
        resumeFile.type &&
        resumeFile.type !== "application/pdf"
    ) {
        showError("Please upload a valid PDF file.");
        return;
    }

    if (resumeFile.size > MAX_FILE_SIZE) {
        showError("Your resume must be smaller than 5 MB.");
        return;
    }

    if (resumeFile.size === 0) {
        showError("The selected file is empty.");
        return;
    }

    if (!targetRole || !ROLE_DESCRIPTIONS[targetRole]) {
        showError("Please select a valid target career role from the dropdown.");
        return;
    }

    setLoading(true);

    try {

        // STEP 1: Extract resume text

        const extractedData = await uploadResume(resumeFile);

        const resumeText = extractedData.extracted_text;

        if (!resumeText || !resumeText.trim()) {
            throw new Error(
                "No readable text was extracted from this PDF."
            );
        }


        // STEP 2: Generate CareerIQ report

        const report = await generateCareerIntelligence({

            resume_text: resumeText,

            target_role: targetRole,

            ...(candidateName && {
                candidate_name: candidateName
            })

        });


        // STEP 3: Render concise dashboard

        renderCareerReport(report);

    } catch (error) {

        console.error("CareerIQ analysis error:", error);

        showError(
            error.message || "Something went wrong."
        );

    } finally {

        setLoading(false);

    }

});


// ==========================================
// API: RESUME UPLOAD
// ==========================================

async function uploadResume(file) {

    const formData = new FormData();

    formData.append("file", file);

    const response = await fetch(
        `${API_BASE_URL}/upload-resume`,
        {
            method: "POST",
            body: formData
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            data.detail || "Resume upload failed."
        );
    }

    return data;

}


// ==========================================
// API: CAREER INTELLIGENCE
// ==========================================

async function generateCareerIntelligence(payload) {

    const response = await fetch(
        `${API_BASE_URL}/unified-career-intelligence`,
        {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(payload)
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            data.detail ||
            "Career intelligence generation failed."
        );
    }

    if (!data.result || typeof data.result !== "object") {
        throw new Error(
            "The server returned an invalid report."
        );
    }

    return data.result;

}


// ==========================================
// MAIN REPORT RENDERER
// ==========================================

function renderCareerReport(report) {

    resultsContainer.replaceChildren();

    const overview = report.candidate_overview || {};
    const readiness = report.career_readiness || {};
    const explanations = report.career_explanations || {};

    const missingSkills = uniqueItems(
        explanations.missing_skills
    );

    const weakSkills = uniqueItems(
        explanations.weak_evidence_skills
    ).filter(skill => !containsItem(missingSkills, skill));

    const supportedSkills = uniqueItems(
        explanations.supported_skills
    ).filter(skill =>
        !containsItem(missingSkills, skill) &&
        !containsItem(weakSkills, skill)
    );


    // HEADER

    const heading = createElement(
        "div",
        "results-heading"
    );

    heading.appendChild(
        createElement(
            "span",
            "results-eyebrow",
            "CAREERIQ INTELLIGENCE"
        )
    );

    heading.appendChild(
        createElement(
            "h2",
            "",
            "Your Career Intelligence Report"
        )
    );

    heading.appendChild(
        createElement(
            "p",
            "",
            "A focused view of your career readiness, skill evidence and development priorities."
        )
    );

    resultsContainer.appendChild(heading);


    // CANDIDATE OVERVIEW

    const overviewCard = createElement(
        "div",
        "dashboard-card candidate-card"
    );

    overviewCard.appendChild(
        createElement(
            "span",
            "card-eyebrow",
            "CANDIDATE PROFILE"
        )
    );

    overviewCard.appendChild(
        createElement(
            "h3",
            "candidate-name",
            overview.candidate_name || "Candidate"
        )
    );

    overviewCard.appendChild(
        createElement(
            "p",
            "candidate-role",
            `Target role: ${overview.target_role || "Not specified"}`
        )
    );

    const metrics = createElement(
        "div",
        "overview-grid"
    );

    addMetric(
        metrics,
        overview.detected_skill_count,
        "Detected Skills"
    );

    addMetric(
        metrics,
        overview.project_count,
        "Projects"
    );

    addMetric(
        metrics,
        overview.professional_experience_count,
        "Professional Experience"
    );

    overviewCard.appendChild(metrics);

    resultsContainer.appendChild(overviewCard);

    // PLAIN-ENGLISH EXPLANATION

    renderPlainEnglishExplanation(
        resultsContainer,
        report
    );

    // CAREER READINESS

    if (isValidNumber(readiness.readiness_score)) {

        const score = Number(readiness.readiness_score);

        const readinessCard = createElement(
            "div",
            "dashboard-card readiness-card"
        );

        const readinessInfo = createElement(
            "div",
            "readiness-info"
        );

        readinessInfo.appendChild(
            createElement(
                "span",
                "card-eyebrow",
                "CAREER READINESS"
            )
        );

        readinessInfo.appendChild(
            createElement(
                "h3",
                "",
                "Your role alignment"
            )
        );

        readinessInfo.appendChild(
            createElement(
                "p",
                "",
                readiness.readiness_category ||
                "Based on the available resume evidence"
            )
        );

        const scoreValue = createElement(
            "div",
            "readiness-score"
        );

        scoreValue.appendChild(
            createElement(
                "strong",
                "",
                score.toFixed(1)
            )
        );

        scoreValue.appendChild(
            createElement(
                "span",
                "",
                "/100"
            )
        );

        readinessCard.append(
            readinessInfo,
            scoreValue
        );

        resultsContainer.appendChild(readinessCard);

    }


    // SKILL COVERAGE PIE CHART

    renderSkillChart(
        resultsContainer,
        supportedSkills,
        weakSkills,
        missingSkills
    );


    // SKILL DETAILS

    const skillSection = createElement(
        "div",
        "dashboard-grid"
    );

    skillSection.appendChild(
        createSkillCard(
            "Supported Skills",
            "Skills for which your resume contains meaningful practical, academic or professional evidence.",
            supportedSkills,
            "supported"
        )
    );

    skillSection.appendChild(
        createSkillCard(
            "Skills Needing Stronger Evidence",
            "These skills were detected, but your resume does not yet provide enough detail to demonstrate your experience with them.",
            weakSkills,
            "weak"
        )
    );

    skillSection.appendChild(
        createSkillCard(
            "Missing Skills",
            "These target-role skills were not detected in the extracted resume information. This does not necessarily mean you do not know them.",
            missingSkills,
            "missing"
        )
    );

    resultsContainer.appendChild(skillSection);


    // ACHIEVEMENT INTELLIGENCE

    renderAchievementSection(
        resultsContainer,
        report.achievement_intelligence || {}
    );


    // DEVELOPMENT STRATEGY

    renderDevelopmentSection(
        resultsContainer,
        report
    );


    // KEY OBSERVATIONS

    const summary = report.intelligence_summary || {};

    renderSimpleListSection(
        resultsContainer,
        "Key Observations",
        summary.key_observations,
        "Insights generated from your resume analysis."
    );


    // TRUST AND RELIABILITY

    renderTrustSection(
        resultsContainer,
        report.trust_and_reliability || {}
    );


    // FULL TECHNICAL REPORT (COLLAPSED)

    renderTechnicalReport(
        resultsContainer,
        report
    );


    resultsContainer.classList.remove("hidden");

    resultsContainer.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

}

// ==========================================
// PLAIN-ENGLISH CAREER EXPLANATION
// ==========================================

function renderPlainEnglishExplanation(container, report) {

    const explanations = report.career_explanations || {};

    const overview = report.candidate_overview || {};

    const readiness = report.career_readiness || {};

    const summary = report.intelligence_summary || {};

    const section = createElement(
        "section",
        "dashboard-card explanation-card"
    );

    section.appendChild(
        createElement(
            "span",
            "card-eyebrow",
            "UNDERSTANDING YOUR REPORT"
        )
    );

    section.appendChild(
        createElement(
            "h3",
            "",
            "What Your Analysis Actually Means"
        )
    );

    section.appendChild(
        createElement(
            "p",
            "section-description",
            "Here is a simple explanation of the findings generated from your resume."
        )
    );


    // 1. ROLE ALIGNMENT

    const readinessOverview =
        explanations.readiness_overview || {};

    const readinessScore =
        readinessOverview.readiness_score ??
        readiness.readiness_score;

    const readinessCategory =
        readinessOverview.readiness_category ||
        readiness.readiness_category ||
        "Not available";

    const roleExplanation =
        readinessOverview.explanation ||
        explanations.required_skill_coverage_explanation ||
        "The system compared the information found in your resume with the requirements of your selected career role.";

    addExplanationItem(
        section,
        "1. Your Career Readiness",
        `Your role alignment score is ${
            isValidNumber(readinessScore)
                ? Number(readinessScore).toFixed(1) + " out of 100"
                : "not available"
        }. Your current classification is "${readinessCategory}". ${roleExplanation} This score is an indicator generated by CareerIQ, not your probability of getting hired.`
    );


    // 2. SKILL DETECTION

    const missingSkills = uniqueItems(
        explanations.missing_skills
    );

    const weakSkills = uniqueItems(
        explanations.weak_evidence_skills
    );

    const supportedSkills = uniqueItems(
        explanations.supported_skills
    );

    const requiredExplanation =
        explanations.required_skill_coverage_explanation ||
        `${missingSkills.length} target-role skills were not detected.`;

    const evidenceExplanation =
        explanations.supporting_evidence_explanation ||
        `${supportedSkills.length} skills have meaningful supporting evidence.`;

    addExplanationItem(
        section,
        "2. Skills Found in Your Resume",
        `${requiredExplanation} This means CareerIQ detected the required skill names or related information in your resume. Detection alone does not prove practical proficiency.`
    );

    addExplanationItem(
        section,
        "3. Strength of Your Skill Evidence",
        `${evidenceExplanation} A skill can appear in your resume but still have weak evidence if you do not explain how you used it, what you built, or what you contributed.`
    );


    // 4. PROJECT RELEVANCE

    if (explanations.project_relevance_explanation) {

        addExplanationItem(
            section,
            "4. Project Relevance",
            explanations.project_relevance_explanation +
            " This indicates that project descriptions contain technologies matching the target role. It does not independently verify the quality or depth of those projects."
        );

    }


    // 5. EXPERIENCE RELEVANCE

    if (explanations.experience_relevance_explanation) {

        let experienceText =
            explanations.experience_relevance_explanation;

        if (
            Number(overview.professional_experience_count || 0) === 0
        ) {

            experienceText +=
                " No professional experience records were detected in the extracted resume. This does not prove that you have no experience; it may mean your experience was not clearly identified by the parser.";

        }

        addExplanationItem(
            section,
            "5. Professional Experience",
            experienceText
        );

    }


    // 6. MISSING VS WEAK EVIDENCE

    addExplanationItem(
        section,
        "6. What Should You Work On?",
        `You have ${weakSkills.length} skill(s) that need stronger evidence and ${missingSkills.length} skill(s) that were not detected. For weak-evidence skills, focus on documenting genuine projects and practical usage. For missing skills, first check whether you already have the skill but did not mention it in your resume.`
    );


    // IMPORTANT INTERPRETATION

    const note = createElement(
        "div",
        "explanation-note"
    );

    note.textContent =
        "Important: CareerIQ analyzes the information available in your resume. A missing or weak-evidence skill does not automatically mean you lack that ability. The system cannot independently verify your actual experience.";

    section.appendChild(note);

    container.appendChild(section);

}


function addExplanationItem(container, title, description) {

    const item = createElement(
        "div",
        "explanation-item"
    );

    item.appendChild(
        createElement(
            "strong",
            "",
            title
        )
    );

    item.appendChild(
        createElement(
            "p",
            "",
            description
        )
    );

    container.appendChild(item);

}

// ==========================================
// SKILL COVERAGE PIE CHART
// ==========================================

function renderSkillChart(
    container,
    supported,
    weak,
    missing
) {

    const total =
        supported.length +
        weak.length +
        missing.length;

    const section = createElement(
        "section",
        "dashboard-card chart-section"
    );

    section.appendChild(
        createElement(
            "span",
            "card-eyebrow",
            "SKILL ANALYSIS"
        )
    );

    section.appendChild(
        createElement(
            "h3",
            "",
            "Role Skill Coverage"
        )
    );

    section.appendChild(
        createElement(
            "p",
            "section-description",
            "Distribution of required skills according to the evidence found in your resume."
        )
    );

    if (total === 0) {

        section.appendChild(
            createElement(
                "p",
                "empty-value",
                "Skill coverage data is not available for this analysis."
            )
        );

        container.appendChild(section);

        return;

    }

    const supportedPercent =
        (supported.length / total) * 100;

    const weakPercent =
        (weak.length / total) * 100;

    const missingPercent =
        (missing.length / total) * 100;

    const supportedEnd = supportedPercent;

    const weakEnd =
        supportedEnd + weakPercent;

    const chartLayout = createElement(
        "div",
        "chart-layout"
    );

    const chart = createElement(
        "div",
        "skill-pie-chart"
    );

    chart.style.background = `
        conic-gradient(
            #16a34a 0% ${supportedEnd}%,
            #f59e0b ${supportedEnd}% ${weakEnd}%,
            #ef4444 ${weakEnd}% 100%
        )
    `;

    const chartCenter = createElement(
        "div",
        "chart-center"
    );

    chartCenter.appendChild(
        createElement(
            "strong",
            "",
            String(total)
        )
    );

    chartCenter.appendChild(
        createElement(
            "span",
            "",
            "Skills"
        )
    );

    chart.appendChild(chartCenter);

    chartLayout.appendChild(chart);


    // CHART LEGEND

    const legend = createElement(
        "div",
        "chart-legend"
    );

    addLegendItem(
        legend,
        "Supported",
        supported.length,
        supportedPercent,
        "legend-supported"
    );

    addLegendItem(
        legend,
        "Weak Evidence",
        weak.length,
        weakPercent,
        "legend-weak"
    );

    addLegendItem(
        legend,
        "Missing",
        missing.length,
        missingPercent,
        "legend-missing"
    );

    chartLayout.appendChild(legend);

    section.appendChild(chartLayout);

    container.appendChild(section);

}


function addLegendItem(
    container,
    label,
    count,
    percentage,
    colorClass
) {

    const item = createElement(
        "div",
        "legend-item"
    );

    const labelGroup = createElement(
        "div",
        "legend-label"
    );

    const dot = createElement(
        "span",
        `legend-dot ${colorClass}`
    );

    labelGroup.append(
        dot,
        createElement("span", "", label)
    );

    const value = createElement(
        "strong",
        "",
        `${count} (${percentage.toFixed(0)}%)`
    );

    item.append(
        labelGroup,
        value
    );

    container.appendChild(item);

}


// ==========================================
// SKILL CARDS
// ==========================================

function createSkillCard(
    title,
    description,
    skills,
    type
) {

    const card = createElement(
        "section",
        `dashboard-card skill-card skill-${type}`
    );

    card.appendChild(
        createElement("h3", "", title)
    );

    card.appendChild(
        createElement(
            "p",
            "section-description",
            description
        )
    );

    const list = createElement(
        "div",
        "skill-tags"
    );

    if (skills.length === 0) {

        list.appendChild(
            createElement(
                "span",
                "empty-value",
                "No items identified."
            )
        );

    } else {

        skills.forEach(skill => {

            list.appendChild(
                createElement(
                    "span",
                    "skill-tag",
                    skill
                )
            );

        });

    }

    card.appendChild(list);

    return card;

}


// ==========================================
// ACHIEVEMENT INTELLIGENCE
// ==========================================

function renderAchievementSection(container, data) {

    const section = createElement(
        "section",
        "dashboard-card report-section"
    );

    section.appendChild(
        createElement(
            "span",
            "card-eyebrow",
            "ACHIEVEMENT INTELLIGENCE"
        )
    );

    section.appendChild(
        createElement(
            "h3",
            "",
            "Your Achievements"
        )
    );

    const count = data.achievement_count;

    if (isValidNumber(count)) {

        section.appendChild(
            createElement(
                "p",
                "achievement-count",
                `${count} achievement${Number(count) === 1 ? "" : "s"} identified`
            )
        );

    }

    const highlights = collectUsefulValues(
        data,
        /suggestion|improvement|insight|recommendation|feedback|assessment|summary|overall_score|average_score|quality_level/i
    );

    if (highlights.length > 0) {

        const list = createElement(
            "ul",
            "compact-list"
        );

        highlights.slice(0, 4).forEach(item => {

            list.appendChild(
                createElement("li", "", item)
            );

        });

        section.appendChild(list);

    } else if (!isValidNumber(count)) {

        section.appendChild(
            createElement(
                "p",
                "empty-value",
                "No achievement assessment details are available."
            )
        );

    }

    container.appendChild(section);

}


// ==========================================
// DEVELOPMENT STRATEGY
// ==========================================

function renderDevelopmentSection(container, report) {

    const strategy = report.unified_development_strategy || {};

    const summary = report.intelligence_summary || {};

    const actions = [
        ...asArray(strategy.recommended_actions),
        ...asArray(strategy.skill_development_actions),
        ...asArray(summary.prioritized_actions)
    ];

    const uniqueActions = [];
    const seen = new Set();

    actions.forEach(action => {

        const text = extractActionText(action);

        if (!text) {
            return;
        }

        const key = text.toLowerCase();

        if (seen.has(key)) {
            return;
        }

        seen.add(key);
        uniqueActions.push(text);

    });

    const section = createElement(
        "section",
        "dashboard-card report-section development-section"
    );

    section.appendChild(
        createElement(
            "span",
            "card-eyebrow",
            "CAREER DEVELOPMENT"
        )
    );

    section.appendChild(
        createElement(
            "h3",
            "",
            "Your Next Priorities"
        )
    );

    section.appendChild(
        createElement(
            "p",
            "section-description",
            "Recommended actions to improve your alignment with the target role."
        )
    );

    if (uniqueActions.length === 0) {

        section.appendChild(
            createElement(
                "p",
                "empty-value",
                "No development recommendations are available."
            )
        );

    } else {

        const list = createElement(
            "ol",
            "priority-list"
        );

        uniqueActions.slice(0, 5).forEach(action => {

            list.appendChild(
                createElement("li", "", action)
            );

        });

        section.appendChild(list);

    }

    container.appendChild(section);

}


// ==========================================
// SIMPLE LIST SECTION
// ==========================================

function renderSimpleListSection(
    container,
    title,
    values,
    description
) {

    const items = asArray(values)
        .map(extractActionText)
        .filter(Boolean);

    if (items.length === 0) {
        return;
    }

    const section = createElement(
        "section",
        "dashboard-card report-section"
    );

    section.appendChild(
        createElement("h3", "", title)
    );

    section.appendChild(
        createElement(
            "p",
            "section-description",
            description
        )
    );

    const list = createElement(
        "ul",
        "compact-list"
    );

    items.slice(0, 5).forEach(item => {

        list.appendChild(
            createElement("li", "", item)
        );

    });

    section.appendChild(list);

    container.appendChild(section);

}


// ==========================================
// TRUST AND RELIABILITY
// ==========================================

function renderTrustSection(container, data) {

    const section = createElement(
        "section",
        "trust-card"
    );

    section.appendChild(
        createElement(
            "h3",
            "",
            "Trust & Reliability"
        )
    );

    section.appendChild(
        createElement(
            "p",
            "",
            data.accuracy_notice ||
            "This report is based on information extracted from the supplied resume. It does not independently verify candidate claims."
        )
    );

    if (data.human_review_required !== undefined) {

        section.appendChild(
            createElement(
                "span",
                "trust-badge",
                data.human_review_required
                    ? "Human review recommended"
                    : "Automated assessment"
            )
        );

    }

    container.appendChild(section);

}


// ==========================================
// COLLAPSED TECHNICAL REPORT
// ==========================================

function renderTechnicalReport(container, report) {

    const details = document.createElement("details");

    details.className = "technical-report";

    const summary = document.createElement("summary");

    summary.textContent = "View Full Technical Report";

    const description = createElement(
        "p",
        "section-description",
        "Complete engine output for detailed inspection."
    );

    const pre = document.createElement("pre");

    pre.className = "technical-json";

    // Safe text rendering; never inject report data as HTML.
    pre.textContent = JSON.stringify(report, null, 2);

    details.append(
        summary,
        description,
        pre
    );

    container.appendChild(details);

}


// ==========================================
// DATA HELPERS
// ==========================================

function createElement(tag, className = "", text = "") {

    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (text !== undefined && text !== null) {
        element.textContent = String(text);
    }

    return element;

}


function addMetric(container, value, label) {

    const card = createElement(
        "div",
        "overview-metric"
    );

    card.appendChild(
        createElement(
            "strong",
            "",
            value ?? "—"
        )
    );

    card.appendChild(
        createElement("span", "", label)
    );

    container.appendChild(card);

}


function uniqueItems(items) {

    const result = [];
    const seen = new Set();

    asArray(items).forEach(item => {

        if (typeof item !== "string") {
            return;
        }

        const value = item.trim();

        if (!value) {
            return;
        }

        const key = value.toLowerCase();

        if (!seen.has(key)) {
            seen.add(key);
            result.push(value);
        }

    });

    return result;

}


function containsItem(items, value) {

    return items.some(
        item => item.toLowerCase() === value.toLowerCase()
    );

}


function asArray(value) {

    return Array.isArray(value) ? value : [];

}


function isValidNumber(value) {

    return (
        value !== null &&
        value !== undefined &&
        value !== "" &&
        Number.isFinite(Number(value))
    );

}


function extractActionText(value) {

    if (typeof value === "string") {
        return value.trim();
    }

    if (!value || typeof value !== "object") {
        return "";
    }

    // Skill development action
    if (value.development_type) {

        const skill = value.skill || "this skill";

        const action =
            value.learning_step ||
            value.reason ||
            "";

        const project =
            value.practical_project || "";

        let result = "";

        if (value.development_type === "evidence_strengthening") {

            result =
                `Strengthen your evidence for ${skill}: ${action}`;

        } else {

            result =
                `Develop ${skill}: ${action}`;

        }

        if (project) {
            result += ` Suggested practical work: ${project}`;
        }

        return result.trim();

    }

    const preferredKeys = [
        "action",
        "recommendation",
        "description",
        "title",
        "reason",
        "suggestion",
        "insight",
        "next_step",
        "learning_step",
        "learning_action",
        "skill"
    ];

    for (const key of preferredKeys) {

        const item = value[key];

        if (typeof item === "string" && item.trim()) {
            return item.trim();
        }

    }

    return "";

}


function collectUsefulValues(
    data,
    keyPattern,
    results = [],
    depth = 0
) {

    if (
        !data ||
        typeof data !== "object" ||
        depth > 4 ||
        results.length >= 8
    ) {
        return results;
    }

    if (Array.isArray(data)) {

        data.forEach(item => {

            if (results.length < 8) {
                collectUsefulValues(
                    item,
                    keyPattern,
                    results,
                    depth + 1
                );
            }

        });

        return results;

    }

    Object.entries(data).forEach(([key, value]) => {

        if (results.length >= 8) {
            return;
        }

        if (
            keyPattern.test(key) &&
            typeof value === "string" &&
            value.trim()
        ) {

            results.push(value.trim());

            return;

        }

        if (
            Array.isArray(value) ||
            (value && typeof value === "object")
        ) {

            collectUsefulValues(
                value,
                keyPattern,
                results,
                depth + 1
            );

        }

    });

    return [...new Set(results)];

}


// ==========================================
// LOADING STATE
// ==========================================

function setLoading(isLoading) {

    const button = careerForm.querySelector(
        ".analyze-button"
    );

    button.disabled = isLoading;

    button.textContent = isLoading
        ? "Analyzing Your Career..."
        : "Generate Career Intelligence";

    if (isLoading) {

        resultsContainer.replaceChildren();

        const message = createElement(
            "div",
            "loading-message",
            "CareerIQ is analyzing your resume and preparing your career intelligence report. This may take a moment."
        );

        resultsContainer.appendChild(message);

        resultsContainer.classList.remove("hidden");

    }

}


// ==========================================
// ERROR HANDLING
// ==========================================

function showError(message) {

    resultsContainer.replaceChildren();

    resultsContainer.appendChild(
        createElement(
            "div",
            "error-message",
            message
        )
    );

    resultsContainer.classList.remove("hidden");

    resultsContainer.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });

}


function hideResults() {

    resultsContainer.replaceChildren();

    resultsContainer.classList.add("hidden");

}