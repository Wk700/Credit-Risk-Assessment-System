import sqlite3

from database.db import DATABASE_PATH


def migrate_database():
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.execute("""
            CREATE TABLE IF NOT EXISTS credit_application_features (
                application_id INTEGER PRIMARY KEY,

                duration_months INTEGER NOT NULL,
                credit_amount REAL NOT NULL,
                installment_rate INTEGER NOT NULL,
                residence_since INTEGER NOT NULL,
                age INTEGER NOT NULL,
                existing_credits INTEGER NOT NULL,
                dependents INTEGER NOT NULL,

                checking_account TEXT NOT NULL,
                credit_history TEXT NOT NULL,
                purpose TEXT NOT NULL,
                savings_account TEXT NOT NULL,
                employment_duration TEXT NOT NULL,
                personal_status_sex TEXT NOT NULL,
                other_debtors TEXT NOT NULL,
                property TEXT NOT NULL,
                other_installment_plans TEXT NOT NULL,
                housing TEXT NOT NULL,
                job TEXT NOT NULL,
                telephone TEXT NOT NULL,
                foreign_worker TEXT NOT NULL,

                FOREIGN KEY (application_id)
                    REFERENCES loan_applications(application_id)
            )
        """)

        connection.commit()

        print("Database migration completed successfully.")
        print("Table created or already exists:")
        print("credit_application_features")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrate_database()