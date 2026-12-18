
import os

import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load private database settings
load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "petpaglus_db")
}


def reset_database():
    print("\nPETPAGLUS DATABASE RESET")
    print("-" * 35)
    print("WARNING: This operation will permanently delete:")
    print("- Pet records")
    print("- Adopter records")
    print("- Adoption history")
    print("- Vaccination records")
    print("\nShelter and staff records will be preserved.")

    confirmation = input(
        "\nType RESET PETPAGLUS to continue: "
    )

    if confirmation != "RESET PETPAGLUS":
        print("Reset cancelled. No records were deleted.")
        return

    if not DB_CONFIG["password"]:
        print("Database password is missing. Check your .env file.")
        return

    conn = None
    cursor = None

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        conn.start_transaction()

        cursor = conn.cursor()

        # Delete child records before parent records.
        cursor.execute("DELETE FROM vaccinations")
        cursor.execute("DELETE FROM adoption")
        cursor.execute("DELETE FROM adopters")
        cursor.execute("DELETE FROM pets")

        conn.commit()

        print("\nDatabase records reset successfully.")

    except (Error, mysql.connector.Error):
        if conn and conn.is_connected():
            conn.rollback()

        print("\nDatabase reset failed. Changes were rolled back.")
        raise

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    reset_database()
