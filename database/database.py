from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

DB_PATH = "career_assistant.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

Base = declarative_base()
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db():
    """Create database tables when the app starts."""
    import database.models  # noqa: F401

    Base.metadata.create_all(bind=engine)

    with engine.begin() as connection:
        table_info = connection.execute(text("PRAGMA table_info(resumes)")).fetchall()
        existing_columns = {column[1] for column in table_info}
        if "feedback" not in existing_columns:
            connection.execute(text("ALTER TABLE resumes ADD COLUMN feedback TEXT"))

        table_info = connection.execute(text("PRAGMA table_info(profiles)")).fetchall()
        existing_columns = {column[1] for column in table_info}
        column_definitions = {
            "theme": "VARCHAR(20) DEFAULT 'system'",
            "email_notifications": "BOOLEAN DEFAULT 1",
            "daily_practice_reminder": "BOOLEAN DEFAULT 1",
            "weekly_progress_report": "BOOLEAN DEFAULT 1",
            "achievement_notifications": "BOOLEAN DEFAULT 1",
            "streak_alerts": "BOOLEAN DEFAULT 1",
            "reminder_time": "VARCHAR(10) DEFAULT '19:00'",
            "practice_days": "VARCHAR(255) DEFAULT 'Monday,Tuesday,Wednesday,Thursday,Friday'",
            "daily_goal_minutes": "INTEGER DEFAULT 20",
            "questions_per_day": "INTEGER DEFAULT 5",
            "preferred_difficulty": "VARCHAR(20) DEFAULT 'Intermediate'",
            "preferred_topics": "TEXT DEFAULT '[]'",
            "timezone": "VARCHAR(50) DEFAULT 'UTC'",
            "dark_mode": "BOOLEAN DEFAULT 1",
            "study_alerts": "BOOLEAN DEFAULT 1",
        }
        for column_name, definition in column_definitions.items():
            if column_name not in existing_columns:
                connection.execute(text(f"ALTER TABLE profiles ADD COLUMN {column_name} {definition}"))

    return engine
