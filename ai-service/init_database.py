from sqlalchemy import text

from database import engine
from achievement_session_model import Base

# Register models with SQLAlchemy metadata.
from achievement_progress_model import AchievementProgressSnapshot


def initialize_database():
    try:
        # Create registered tables.
        Base.metadata.create_all(bind=engine)

        # Add foreign-key constraint to the existing Java candidates table.
        with engine.begin() as connection:
            connection.execute(
                text("""
                    DO $$
                    BEGIN
                        IF NOT EXISTS (
                            SELECT 1
                            FROM pg_constraint
                            WHERE conname = 'fk_achievement_progress_candidate'
                        ) THEN
                            ALTER TABLE achievement_progress_snapshots
                            ADD CONSTRAINT fk_achievement_progress_candidate
                            FOREIGN KEY (candidate_id)
                            REFERENCES candidates(id)
                            ON DELETE CASCADE;
                        END IF;
                    END
                    $$;
                """)
            )

        print("Database tables initialized successfully!")
        print("Achievement progress foreign key configured successfully!")

    except Exception as error:
        print("Database initialization failed:", error)
        raise


if __name__ == "__main__":
    initialize_database()