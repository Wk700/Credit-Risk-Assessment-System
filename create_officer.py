from getpass import getpass

from werkzeug.security import generate_password_hash

from database.db import get_connection


def create_officer():
    print("\n=== Create Officer Account ===")

    full_name = input("Enter officer's full name: ").strip()
    email = input("Enter officer's email: ").strip().lower()
    password = getpass("Enter officer password: ")
    confirm_password = getpass("Confirm officer password: ")

    if not full_name or not email or not password:
        print("Error: All fields are required.")
        return

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    if len(password) < 8:
        print("Error: Password must contain at least 8 characters.")
        return

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT user_id FROM users WHERE email = ?",
            (email,),
        )

        if cursor.fetchone():
            print("Error: An account with this email already exists.")
            return

        cursor.execute(
            """
            INSERT INTO users (
                full_name,
                email,
                password_hash,
                role
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                full_name,
                email,
                generate_password_hash(password),
                "officer",
            ),
        )

        connection.commit()

        print("\nOfficer account created successfully!")
        print(f"Name: {full_name}")
        print(f"Email: {email}")
        print("Role: officer")

    except Exception as error:
        connection.rollback()
        print(f"Error creating officer account: {error}")

    finally:
        connection.close()


if __name__ == "__main__":
    create_officer()

