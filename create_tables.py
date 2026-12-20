
from sqlalchemy import inspect, text

from app.database.connection import engine
from app.database.models import Base


def create_tables():

    # 1. Create tables that do not already exist
    Base.metadata.create_all(bind=engine)

    print("Database tables checked successfully!")

    # 2. Check complaints.idempotency_key column
    inspector = inspect(engine)

    complaint_columns = [
        column["name"]
        for column in inspector.get_columns("complaints")
    ]

    if "idempotency_key" not in complaint_columns:

        with engine.begin() as connection:
            connection.execute(
                text("""
                    ALTER TABLE complaints
                    ADD COLUMN idempotency_key VARCHAR(100)
                """)
            )

        print("Added idempotency_key column successfully!")

    else:
        print("idempotency_key column already exists!")

    # 3. Create unique index for idempotency_key
    with engine.begin() as connection:
        connection.execute(
            text("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                uq_complaints_idempotency_key
                ON complaints (idempotency_key)
            """)
        )

    print("Unique index checked successfully!")

    # 4. Check departments.is_active column
    inspector = inspect(engine)

    department_columns = [
        column["name"]
        for column in inspector.get_columns("departments")
    ]

    if "is_active" not in department_columns:

        with engine.begin() as connection:
            connection.execute(
                text("""
                    ALTER TABLE departments
                    ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT TRUE
                """)
            )

        print("Added department is_active column successfully!")

    else:
        print("Department is_active column already exists!")

    # 5. Check users.password_hash column
    inspector = inspect(engine)

    user_columns = [
        column["name"]
        for column in inspector.get_columns("users")
    ]

    if "password_hash" not in user_columns:

        with engine.begin() as connection:
            connection.execute(
                text("""
                    ALTER TABLE users
                    ADD COLUMN password_hash VARCHAR(255) NULL
                """)
            )

        print("Added users.password_hash column successfully!")

    else:
        print("users.password_hash column already exists!")

    print("Database migration completed successfully!")


if __name__ == "__main__":
    create_tables()
