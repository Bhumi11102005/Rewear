
import os
import sqlite3
import uuid
import math
from datetime import date
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename


app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "rewear-development-secret-key"
)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

DATABASE = os.path.join(app.instance_path, "rewear.db")
UPLOAD_FOLDER = os.path.join(app.static_folder, "uploads")

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


# DATABASE CONNECTION

def get_db():
    os.makedirs(app.instance_path, exist_ok=True)

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# IMAGE VALIDATION

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def save_uploaded_image(image):
    safe_name = secure_filename(image.filename)
    extension = safe_name.rsplit(".", 1)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}.{extension}"

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    image.save(os.path.join(UPLOAD_FOLDER, unique_filename))

    return unique_filename


# DATABASE TABLES

def init_db():

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    with get_db() as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS outfits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                price REAL NOT NULL,
                image_filename TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        columns = [
            row["name"]
            for row in db.execute(
                "PRAGMA table_info(outfits)"
            ).fetchall()
        ]

        if "image_filename" not in columns:
            db.execute("""
                ALTER TABLE outfits
                ADD COLUMN image_filename TEXT
            """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                outfit_id INTEGER NOT NULL,
                renter_id INTEGER NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                total_price REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (outfit_id) REFERENCES outfits(id),
                FOREIGN KEY (renter_id) REFERENCES users(id)
            )
        """)


# LOGIN REQUIRED

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please login first.")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


# HOME PAGE

@app.route("/")
def home():

    with get_db() as db:
        outfits = db.execute("""
            SELECT
                outfits.*,
                users.name AS owner_name
            FROM outfits
            JOIN users ON outfits.user_id = users.id
            ORDER BY outfits.id DESC
        """).fetchall()

    return render_template("index.html", outfits=outfits)


# REGISTER

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not name or not email or not password:
            flash("Please fill in all fields.")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must be at least 6 characters.")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        try:
            with get_db() as db:
                db.execute("""
                    INSERT INTO users (name, email, password)
                    VALUES (?, ?, ?)
                """, (name, email, hashed_password))

            flash("Account created successfully! Please log in.")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("This email is already registered.")
            return redirect(url_for("register"))

    return render_template("register.html")


# LOGIN

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]

        with get_db() as db:
            user = db.execute("""
                SELECT * FROM users WHERE email = ?
            """, (email,)).fetchone()

        if user and check_password_hash(user["password"], password):

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            flash("Welcome back, " + user["name"] + "!")
            return redirect(url_for("home"))

        flash("Invalid email or password.")
        return redirect(url_for("login"))

    return render_template("login.html")


# LOGOUT

@app.route("/logout")
def logout():

    session.clear()
    flash("You have been logged out.")

    return redirect(url_for("home"))


# ADD OUTFIT

@app.route("/add-outfit", methods=["GET", "POST"])
@login_required
def add_outfit():

    if request.method == "POST":

        name = request.form["name"].strip()
        category = request.form["category"]
        description = request.form["description"].strip()
        image = request.files.get("image")

        try:
            price = float(request.form["price"])
        except (ValueError, TypeError):
            flash("Please enter a valid rental price.")
            return redirect(url_for("add_outfit"))

        if not name or not description or price <= 0:
            flash("Please enter valid outfit details.")
            return redirect(url_for("add_outfit"))

        if not image or image.filename == "":
            flash("Please select an outfit photo.")
            return redirect(url_for("add_outfit"))

        if not allowed_file(image.filename):
            flash("Only JPG, JPEG, PNG and WEBP images are allowed.")
            return redirect(url_for("add_outfit"))

        unique_filename = save_uploaded_image(image)

        with get_db() as db:
            db.execute("""
                INSERT INTO outfits
                (user_id, name, category, description, price, image_filename)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                session["user_id"],
                name,
                category,
                description,
                price,
                unique_filename
            ))

        flash("Your outfit has been listed successfully!")
        return redirect(url_for("my_listings"))

    return render_template("add_outfit.html")


# MY LISTINGS

@app.route("/my-listings")
@login_required
def my_listings():

    with get_db() as db:
        outfits = db.execute("""
            SELECT * FROM outfits
            WHERE user_id = ?
            ORDER BY id DESC
        """, (session["user_id"],)).fetchall()

    return render_template("my_listings.html", outfits=outfits)


# EDIT OUTFIT

@app.route("/edit-outfit/<int:outfit_id>", methods=["GET", "POST"])
@login_required
def edit_outfit(outfit_id):

    with get_db() as db:
        outfit = db.execute("""
            SELECT * FROM outfits
            WHERE id = ? AND user_id = ?
        """, (outfit_id, session["user_id"])).fetchone()

    if outfit is None:
        flash("Outfit not found or you do not have permission to edit it.")
        return redirect(url_for("my_listings"))

    if request.method == "POST":

        name = request.form["name"].strip()
        category = request.form["category"]
        description = request.form["description"].strip()
        image = request.files.get("image")

        try:
            price = float(request.form["price"])
        except (ValueError, TypeError):
            flash("Please enter a valid rental price.")
            return redirect(url_for("edit_outfit", outfit_id=outfit_id))

        if not name or not description or price <= 0:
            flash("Please enter valid outfit details.")
            return redirect(url_for("edit_outfit", outfit_id=outfit_id))

        new_filename = outfit["image_filename"]

        if image and image.filename:

            if not allowed_file(image.filename):
                flash("Only JPG, JPEG, PNG and WEBP images are allowed.")
                return redirect(url_for("edit_outfit", outfit_id=outfit_id))

            new_filename = save_uploaded_image(image)

        with get_db() as db:
            db.execute("""
                UPDATE outfits
                SET name = ?,
                    category = ?,
                    description = ?,
                    price = ?,
                    image_filename = ?
                WHERE id = ? AND user_id = ?
            """, (
                name,
                category,
                description,
                price,
                new_filename,
                outfit_id,
                session["user_id"]
            ))

        if (
            new_filename != outfit["image_filename"]
            and outfit["image_filename"]
        ):
            old_path = os.path.join(
                UPLOAD_FOLDER,
                outfit["image_filename"]
            )

            if os.path.exists(old_path):
                os.remove(old_path)

        flash("Your outfit has been updated successfully!")
        return redirect(url_for("my_listings"))

    return render_template("edit_outfit.html", outfit=outfit)


# DELETE OUTFIT

@app.route("/delete-outfit/<int:outfit_id>", methods=["POST"])
@login_required
def delete_outfit(outfit_id):

    with get_db() as db:

        outfit = db.execute("""
            SELECT * FROM outfits
            WHERE id = ? AND user_id = ?
        """, (outfit_id, session["user_id"])).fetchone()

        if outfit is None:
            flash("Outfit not found.")
            return redirect(url_for("my_listings"))

        # Preserve booking history. Do not delete an outfit
        # if any booking records exist for it.

        existing_booking = db.execute("""
            SELECT id FROM bookings
            WHERE outfit_id = ?
            LIMIT 1
        """, (outfit_id,)).fetchone()

        if existing_booking:
            flash(
                "This outfit has booking history and cannot be deleted."
            )
            return redirect(url_for("my_listings"))

        db.execute("""
            DELETE FROM outfits
            WHERE id = ? AND user_id = ?
        """, (outfit_id, session["user_id"]))

    if outfit["image_filename"]:
        image_path = os.path.join(
            UPLOAD_FOLDER,
            outfit["image_filename"]
        )

        if os.path.exists(image_path):
            os.remove(image_path)

    flash("Your outfit has been deleted.")
    return redirect(url_for("my_listings"))


# BOOK OUTFIT

@app.route("/book/<int:outfit_id>", methods=["GET", "POST"])
@login_required
def book_outfit(outfit_id):

    with get_db() as db:
        outfit = db.execute("""
            SELECT
                outfits.*,
                users.name AS owner_name
            FROM outfits
            JOIN users ON outfits.user_id = users.id
            WHERE outfits.id = ?
        """, (outfit_id,)).fetchone()

    if outfit is None:
        flash("Outfit not found.")
        return redirect(url_for("home"))

    if outfit["user_id"] == session["user_id"]:
        flash("You cannot rent your own outfit.")
        return redirect(url_for("home"))

    if request.method == "POST":

        try:
            start_date = date.fromisoformat(request.form["start_date"])
            end_date = date.fromisoformat(request.form["end_date"])
        except (ValueError, TypeError):
            flash("Please select valid rental dates.")
            return redirect(url_for("book_outfit", outfit_id=outfit_id))

        if start_date < date.today():
            flash("Rental start date cannot be in the past.")
            return redirect(url_for("book_outfit", outfit_id=outfit_id))

        if end_date < start_date:
            flash("Return date cannot be before the start date.")
            return redirect(url_for("book_outfit", outfit_id=outfit_id))

        rental_days = (end_date - start_date).days + 1
        price_blocks = math.ceil(rental_days / 3)
        total_price = outfit["price"] * price_blocks

        with get_db() as db:

            overlapping = db.execute("""
                SELECT id FROM bookings
                WHERE outfit_id = ?
                AND status IN ('pending', 'approved')
                AND start_date <= ?
                AND end_date >= ?
            """, (
                outfit_id,
                end_date.isoformat(),
                start_date.isoformat()
            )).fetchone()

            if overlapping:
                flash("This outfit is already requested or booked for some of those dates.")
                return redirect(url_for("book_outfit", outfit_id=outfit_id))

            db.execute("""
                INSERT INTO bookings
                (outfit_id, renter_id, start_date, end_date, total_price, status)
                VALUES (?, ?, ?, ?, ?, 'pending')
            """, (
                outfit_id,
                session["user_id"],
                start_date.isoformat(),
                end_date.isoformat(),
                total_price
            ))

        flash("Your booking request has been sent to the owner!")
        return redirect(url_for("my_bookings"))

    return render_template(
        "book_outfit.html",
        outfit=outfit,
        today=date.today().isoformat()
    )


# MY BOOKINGS

@app.route("/my-bookings")
@login_required
def my_bookings():

    with get_db() as db:
        bookings = db.execute("""
            SELECT
                bookings.*,
                outfits.name AS outfit_name,
                outfits.category,
                outfits.image_filename,
                users.name AS owner_name
            FROM bookings
            JOIN outfits ON bookings.outfit_id = outfits.id
            JOIN users ON outfits.user_id = users.id
            WHERE bookings.renter_id = ?
            ORDER BY bookings.id DESC
        """, (session["user_id"],)).fetchall()

    return render_template("my_bookings.html", bookings=bookings)


# OWNER BOOKING REQUESTS

@app.route("/booking-requests")
@login_required
def booking_requests():

    with get_db() as db:
        bookings = db.execute("""
            SELECT
                bookings.*,
                outfits.name AS outfit_name,
                outfits.category,
                outfits.image_filename,
                users.name AS renter_name,
                users.email AS renter_email
            FROM bookings
            JOIN outfits ON bookings.outfit_id = outfits.id
            JOIN users ON bookings.renter_id = users.id
            WHERE outfits.user_id = ?
            ORDER BY bookings.id DESC
        """, (session["user_id"],)).fetchall()

    return render_template(
        "booking_requests.html",
        bookings=bookings
    )


# APPROVE OR REJECT BOOKING

@app.route("/booking/<int:booking_id>/update", methods=["POST"])
@login_required
def update_booking(booking_id):

    new_status = request.form.get("status")

    if new_status not in ["approved", "rejected"]:
        flash("Invalid booking action.")
        return redirect(url_for("booking_requests"))

    with get_db() as db:

        booking = db.execute("""
            SELECT
                bookings.*,
                outfits.user_id AS owner_id
            FROM bookings
            JOIN outfits ON bookings.outfit_id = outfits.id
            WHERE bookings.id = ?
        """, (booking_id,)).fetchone()

        if booking is None:
            flash("Booking not found.")
            return redirect(url_for("booking_requests"))

        if booking["owner_id"] != session["user_id"]:
            flash("You are not allowed to manage this booking.")
            return redirect(url_for("home"))

        if booking["status"] != "pending":
            flash("This booking request has already been processed.")
            return redirect(url_for("booking_requests"))

        if new_status == "approved":

            conflict = db.execute("""
                SELECT id FROM bookings
                WHERE outfit_id = ?
                AND id != ?
                AND status = 'approved'
                AND start_date <= ?
                AND end_date >= ?
            """, (
                booking["outfit_id"],
                booking_id,
                booking["end_date"],
                booking["start_date"]
            )).fetchone()

            if conflict:
                flash("These dates conflict with another approved booking.")
                return redirect(url_for("booking_requests"))

        db.execute("""
            UPDATE bookings
            SET status = ?
            WHERE id = ?
        """, (new_status, booking_id))

    flash("Booking request " + new_status + " successfully.")
    return redirect(url_for("booking_requests"))


# LARGE FILE ERROR

@app.errorhandler(413)
def file_too_large(error):
    flash("Image is too large. Maximum size is 5 MB.")
    return redirect(url_for("add_outfit"))

from password_reset import register_password_reset_routes

register_password_reset_routes(app, get_db)
# START APPLICATION

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
