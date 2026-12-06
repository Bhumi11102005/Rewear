
from flask import (
    render_template, request, redirect,
    url_for, flash, session
)
from werkzeug.security import generate_password_hash


def register_password_reset_routes(app, get_db):

    @app.route("/forgot-password", methods=["GET", "POST"])
    def forgot_password():

        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()

            with get_db() as db:
                user = db.execute(
                    "SELECT id FROM users WHERE email = ?",
                    (email,)
                ).fetchone()

            if user is None:
                flash("No account found with that email address.")
                return redirect(url_for("forgot_password"))

            session["password_reset_email"] = email
            return redirect(url_for("reset_password"))

        return render_template("forgot_password.html")

    @app.route("/reset-password", methods=["GET", "POST"])
    def reset_password():

        email = session.get("password_reset_email")

        if not email:
            flash("Please enter your registered email first.")
            return redirect(url_for("forgot_password"))

        if request.method == "POST":
            password = request.form.get("password", "")
            confirm_password = request.form.get(
                "confirm_password", ""
            )

            if len(password) < 6:
                flash("Password must be at least 6 characters.")
                return redirect(url_for("reset_password"))

            if password != confirm_password:
                flash("Passwords do not match.")
                return redirect(url_for("reset_password"))

            hashed_password = generate_password_hash(password)

            with get_db() as db:
                db.execute(
                    "UPDATE users SET password = ? WHERE email = ?",
                    (hashed_password, email)
                )

            session.pop("password_reset_email", None)

            flash("Password reset successfully! Please log in.")
            return redirect(url_for("login"))

        return render_template("reset_password.html")
