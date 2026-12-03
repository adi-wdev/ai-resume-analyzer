from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import uuid4

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


# ==========================================
# ENUMS
# ==========================================

class EvidenceSource(str, Enum):
    RESUME = "resume"
    USER_INPUT = "user_input"
    IMPORTED_PROFILE = "imported_profile"
    OTHER = "other"


class DetectionMethod(str, Enum):
    KEYWORD_MATCH = "keyword_match"
    ALIAS_MATCH = "alias_match"
    MANUAL_ENTRY = "manual_entry"
    OTHER = "other"


class AssessmentStatus(str, Enum):
    NOT_ASSESSED = "not_assessed"
    EVIDENCE_AVAILABLE = "evidence_available"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    HUMAN_REVIEW_REQUIRED = "human_review_required"


class ProficiencyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class ProficiencyBasis(str, Enum):
    SELF_REPORTED = "self_reported"
    HUMAN_ASSESSED = "human_assessed"
    SYSTEM_INFERRED = "system_inferred"


# ==========================================
# EVIDENCE MODEL
# ==========================================

class EvidenceRecord(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    evidence_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    text: str = Field(
        min_length=1,
        description="Original text supporting the detected information.",
    )

    source: EvidenceSource

    source_section: Optional[str] = None

    line_number: Optional[int] = Field(
        default=None,
        ge=1,
    )

    source_reference: Optional[str] = None

    evidence_type: Optional[str] = None

    signal_strength: Optional[str] = None

    explanation: Optional[str] = None

    @field_validator("text")
    @classmethod
    def validate_text(cls, value):
        if not value:
            raise ValueError("Evidence text cannot be empty.")

        return value

# ==========================================
# SKILL MODEL
# ==========================================

class SkillRecord(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        validate_assignment=True,
    )

    skill_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    name: str = Field(
        min_length=1,
        description="Canonical skill name.",
    )

    detection_method: DetectionMethod

    assessment_status: AssessmentStatus = (
        AssessmentStatus.NOT_ASSESSED
    )

    evidence: list[EvidenceRecord] = Field(
        default_factory=list
    )

    proficiency: Optional[ProficiencyLevel] = None

    proficiency_basis: Optional[ProficiencyBasis] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if not value:
            raise ValueError("Skill name cannot be empty.")

        return value

    @model_validator(mode="after")
    def validate_proficiency(self):

        if self.proficiency is not None:
            if self.proficiency_basis is None:
                raise ValueError(
                    "A proficiency basis is required "
                    "when proficiency is provided."
                )

        if self.proficiency is None:
            if self.proficiency_basis is not None:
                raise ValueError(
                    "Proficiency basis cannot exist "
                    "without a proficiency level."
                )

        if (
            self.assessment_status
            == AssessmentStatus.EVIDENCE_AVAILABLE
            and not self.evidence
        ):
            raise ValueError(
                "Evidence must be provided when "
                "assessment status is evidence_available."
            )

        return self


# ==========================================
# CANDIDATE PROFILE MODEL
# ==========================================

class CandidateProfile(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        validate_assignment=True,
    )

    profile_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    schema_version: str = "1.0"

    candidate_name: Optional[str] = None

    target_roles: list[str] = Field(
        default_factory=list
    )

    skills: list[SkillRecord] = Field(
        default_factory=list
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("target_roles")
    @classmethod
    def validate_target_roles(cls, roles):

        cleaned_roles = []

        for role in roles:
            role = role.strip()

            if role and role not in cleaned_roles:
                cleaned_roles.append(role)

        return cleaned_roles

    @model_validator(mode="after")
    def validate_unique_skills(self):

        skill_names = [
            skill.name.casefold()
            for skill in self.skills
        ]

        if len(skill_names) != len(set(skill_names)):
            raise ValueError(
                "Duplicate skills are not allowed "
                "in a candidate profile."
            )

        return self