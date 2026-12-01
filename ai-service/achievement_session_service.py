from uuid import UUID

from achievement_session_repository import (
    create_achievement_session,
    get_achievement_session,
    update_achievement_session
)

from achievement_workflow import (
    run_achievement_improvement_workflow
)


def serialize_session(session):
    if session is None:
        return None

    return {
        "session_id": str(session.session_id),
        "original_statement": session.original_statement,
        "candidate_answers": session.candidate_answers,
        "workflow_result": session.workflow_result,
        "created_at": session.created_at.isoformat(),
        "updated_at": session.updated_at.isoformat()
    }


def start_achievement_session(original_statement):

    if not isinstance(original_statement, str):
        raise ValueError("Original statement must be a string.")

    if not original_statement.strip():
        raise ValueError("Original statement cannot be empty.")

    original_statement = original_statement.strip()

    workflow_result = run_achievement_improvement_workflow(
        original_statement,
        {}
    )

    session = create_achievement_session(original_statement)

    update_achievement_session(
        session.session_id,
        {},
        workflow_result
    )

    saved_session = get_achievement_session(session.session_id)

    return serialize_session(saved_session)


def continue_achievement_session(session_id, new_answers):

    try:
        session_id = UUID(str(session_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Invalid achievement session ID.")

    if not isinstance(new_answers, dict):
        raise ValueError("Candidate answers must be a dictionary.")

    session = get_achievement_session(session_id)

    if session is None:
        return None

    existing_answers = session.candidate_answers or {}

    # Preserve previous answers and merge new information.
    updated_answers = {
        **existing_answers,
        **new_answers
    }

    workflow_result = run_achievement_improvement_workflow(
        session.original_statement,
        updated_answers
    )

    update_achievement_session(
        session_id,
        updated_answers,
        workflow_result
    )

    updated_session = get_achievement_session(session_id)

    return serialize_session(updated_session)


def retrieve_achievement_session(session_id):

    try:
        session_id = UUID(str(session_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Invalid achievement session ID.")

    session = get_achievement_session(session_id)

    return serialize_session(session)