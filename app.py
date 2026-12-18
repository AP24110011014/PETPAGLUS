
import os

import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

# Load private configuration from .env
load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "petpaglus_db")
}


def get_db_connection():
    """Create and return a MySQL database connection."""
    if not app.secret_key or not DB_CONFIG["password"]:
        raise RuntimeError(
            "Missing Flask or database configuration. "
            "Check your .env file."
        )

    return mysql.connector.connect(**DB_CONFIG)


@app.route("/")
def index():
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM pets WHERE status = 'available'"
        )
        pets = cursor.fetchall()

        return render_template("index.html", pets=pets)

    except (Error, RuntimeError):
        app.logger.exception("Unable to load available pets.")
        flash("Unable to load pets. Please check the database.", "danger")
        return render_template("index.html", pets=[]), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/add_pet", methods=["GET", "POST"])
def add_pet():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        pet_type = request.form.get("type", "").strip()

        try:
            years = int(request.form.get("years", "0"))
            months = int(request.form.get("months", "0"))

            if not name or not pet_type:
                raise ValueError("Pet name and type are required.")

            if years < 0 or months < 0 or months > 11:
                raise ValueError("Enter a valid pet age.")

            age_parts = []

            if years > 0:
                age_parts.append(
                    f"{years} year{'s' if years != 1 else ''}"
                )

            if months > 0:
                age_parts.append(
                    f"{months} month{'s' if months != 1 else ''}"
                )

            age = ", ".join(age_parts) if age_parts else "0 months"

        except ValueError:
            flash("Please enter valid pet details and age.", "danger")
            return render_template("add_pet.html"), 400

        conn = None
        cursor = None

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO pets (name, type, age)
                VALUES (%s, %s, %s)
                """,
                (name, pet_type, age)
            )

            conn.commit()
            flash("Pet added successfully!", "success")
            return redirect(url_for("index"))

        except (Error, RuntimeError):
            if conn and conn.is_connected():
                conn.rollback()

            app.logger.exception("Unable to add pet.")
            flash("Unable to add pet. Please try again.", "danger")

        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    return render_template("add_pet.html")


@app.route("/adopt/<int:pet_id>", methods=["GET", "POST"])
def adopt(pet_id):
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM pets WHERE pet_id = %s",
            (pet_id,)
        )
        pet = cursor.fetchone()

        if not pet or pet["status"] != "available":
            flash("Pet is not available for adoption.", "warning")
            return redirect(url_for("index"))

        if request.method == "POST":
            adopter_name = request.form.get(
                "adopter_name", ""
            ).strip()

            phone = request.form.get("phone", "").strip()

            if not adopter_name or not phone:
                flash("Please enter your name and phone number.", "danger")
                return render_template("adopt.html", pet=pet), 400

            try:
                # Prevent two users from adopting the same pet.
                cursor.execute(
                    """
                    UPDATE pets
                    SET status = 'adopted'
                    WHERE pet_id = %s AND status = 'available'
                    """,
                    (pet_id,)
                )

                if cursor.rowcount != 1:
                    conn.rollback()
                    flash(
                        "Sorry, this pet is no longer available.",
                        "warning"
                    )
                    return redirect(url_for("index"))

                cursor.execute(
                    """
                    INSERT INTO adopters (name, phone)
                    VALUES (%s, %s)
                    """,
                    (adopter_name, phone)
                )

                adopter_id = cursor.lastrowid

                cursor.execute(
                    """
                    INSERT INTO adoption (pet_id, adopter_id)
                    VALUES (%s, %s)
                    """,
                    (pet_id, adopter_id)
                )

                conn.commit()

                flash("Pet adopted successfully!", "success")
                return redirect(url_for("index"))

            except Error:
                conn.rollback()
                app.logger.exception("Unable to complete adoption.")
                flash(
                    "Adoption could not be completed. Please try again.",
                    "danger"
                )

        return render_template("adopt.html", pet=pet)

    except (Error, RuntimeError):
        if conn and conn.is_connected():
            conn.rollback()

        app.logger.exception("Unable to process adoption.")
        flash("Unable to process your request.", "danger")
        return redirect(url_for("index"))

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/adopted")
def adopted_pets():
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                p.name AS pet_name,
                p.type,
                a.name AS adopter_name,
                ad.adoption_date
            FROM pets p
            JOIN adoption ad ON p.pet_id = ad.pet_id
            JOIN adopters a ON ad.adopter_id = a.adopter_id
            WHERE p.status = 'adopted'
            ORDER BY ad.adoption_date DESC
        """

        cursor.execute(query)
        adopted_list = cursor.fetchall()

        return render_template(
            "adopted.html",
            adopted_list=adopted_list
        )

    except (Error, RuntimeError):
        app.logger.exception("Unable to load adopted pets.")
        flash("Unable to load adoption records.", "danger")
        return render_template("adopted.html", adopted_list=[]), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/shelters")
def shelters():
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM shelters")
        shelter_list = cursor.fetchall()

        return render_template(
            "shelters.html",
            shelters=shelter_list
        )

    except (Error, RuntimeError):
        app.logger.exception("Unable to load shelters.")
        flash("Unable to load shelter records.", "danger")
        return render_template("shelters.html", shelters=[]), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/staff")
def staff():
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                st.name,
                st.role,
                sh.name AS shelter_name
            FROM staff st
            LEFT JOIN shelters sh
                ON st.shelter_id = sh.shelter_id
        """

        cursor.execute(query)
        staff_list = cursor.fetchall()

        return render_template(
            "staff.html",
            staff_list=staff_list
        )

    except (Error, RuntimeError):
        app.logger.exception("Unable to load staff.")
        flash("Unable to load staff records.", "danger")
        return render_template("staff.html", staff_list=[]), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/vaccinations")
def vaccinations():
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                v.vaccine_name,
                v.vaccination_date,
                p.name AS pet_name
            FROM vaccinations v
            LEFT JOIN pets p ON v.pet_id = p.pet_id
            ORDER BY v.vaccination_date DESC
        """

        cursor.execute(query)
        vaccination_list = cursor.fetchall()

        return render_template(
            "vaccinations.html",
            vaccinations=vaccination_list
        )

    except (Error, RuntimeError):
        app.logger.exception("Unable to load vaccination records.")
        flash("Unable to load vaccination records.", "danger")
        return render_template("vaccinations.html", vaccinations=[]), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    app.run(debug=True)
