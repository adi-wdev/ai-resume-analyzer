from database import engine
from achievement_session_model import Base


def initialize_database():
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables initialized successfully!")

    except Exception as error:
        print("Database initialization failed:", error)
        raise


if __name__ == "__main__":
    initialize_database()