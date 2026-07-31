import os
import uuid

from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from config import Config
from extensions import db,mail
from models import Registration

from datetime import datetime

from flask import send_file

from services.excel_service import create_registrations_excel

ALLOWED_IMAGE_EXTENSIONS = {
    "jpg",
    "jpeg",
    "png",
    "webp"
}


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    app.config["POSTER_UPLOAD_FOLDER"] = os.path.join(
        app.root_path,
        "static",
        "uploads",
        "posters"
    )

    app.config["PAYMENT_UPLOAD_FOLDER"] = os.path.join(
        app.root_path,
        "static",
        "uploads",
        "payments"
    )

    os.makedirs(
        app.config["POSTER_UPLOAD_FOLDER"],
        exist_ok=True
    )

    os.makedirs(
        app.config["PAYMENT_UPLOAD_FOLDER"],
        exist_ok=True
    )

    db.init_app(app)

    with app.app_context():
        db.create_all()

    register_routes(app)

    return app


def allowed_image(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_IMAGE_EXTENSIONS
    )


def save_uploaded_image(file, upload_folder, prefix):
    if not file or not file.filename:
        return None

    if not allowed_image(file.filename):
        raise ValueError(
            "Only JPG, JPEG, PNG and WEBP images are allowed."
        )

    original_filename = secure_filename(file.filename)
    extension = original_filename.rsplit(".", 1)[1].lower()

    unique_filename = (
        f"{prefix}_{uuid.uuid4().hex}.{extension}"
    )

    file.save(
        os.path.join(
            upload_folder,
            unique_filename
        )
    )

    return unique_filename


def generate_registration_id():
    latest_registration = (
        Registration.query
        .order_by(Registration.id.desc())
        .first()
    )

    next_number = 1

    if latest_registration:
        next_number = latest_registration.id + 1

    return f"SFC-2026-{next_number:04d}"


def register_routes(app):

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/rules")
    def rules():
        return render_template("rules.html")

    @app.route("/admin/export-excel")
    def export_excel():
        registrations = (
            db.session.execute(
                db.select(Registration)
                .order_by(Registration.created_at.desc())
            )
            .scalars()
            .all()
        )

        excel_file = create_registrations_excel(
            registrations
        )

        current_date = datetime.now().strftime("%Y-%m-%d")

        filename = (
            f"shortfilm_registrations_{current_date}.xlsx"
        )

        return send_file(
            excel_file,
            as_attachment=True,
            download_name=filename,
            mimetype=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            )
        )

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "GET":
            return render_template("register.html")

        director_name = request.form.get(
            "director_name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        phone = request.form.get(
            "phone",
            ""
        ).strip()

        whatsapp = request.form.get(
            "whatsapp",
            ""
        ).strip()

        city = request.form.get(
            "city",
            ""
        ).strip()

        team_name = request.form.get(
            "team_name",
            ""
        ).strip()

        producer_name = request.form.get(
            "producer_name",
            ""
        ).strip()

        team_size_text = request.form.get(
            "team_size",
            ""
        ).strip()

        film_title = request.form.get(
            "film_title",
            ""
        ).strip()

        genre = request.form.get(
            "genre",
            ""
        ).strip()

        language = request.form.get(
            "language",
            ""
        ).strip()

        duration = request.form.get(
            "duration",
            ""
        ).strip()

        film_link = request.form.get(
            "film_link",
            ""
        ).strip()

        logline = request.form.get(
            "logline",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        payment_method = request.form.get(
            "payment_method",
            ""
        ).strip()

        transaction_id = request.form.get(
            "transaction_id",
            ""
        ).strip()

        original_work = request.form.get("original_work")
        screening_permission = request.form.get(
            "screening_permission"
        )
        accept_rules = request.form.get("accept_rules")

        required_values = {
            "Director name": director_name,
            "Email": email,
            "Phone": phone,
            "City": city,
            "Film title": film_title,
            "Genre": genre,
            "Language": language,
            "Duration": duration,
            "Logline": logline
        }

        missing_fields = [
            field_name
            for field_name, value in required_values.items()
            if not value
        ]

        if missing_fields:
            flash(
                "Please complete: "
                + ", ".join(missing_fields),
                "error"
            )

            return render_template("register.html")

        if not (
            original_work
            and screening_permission
            and accept_rules
        ):
            flash(
                "You must accept all declarations.",
                "error"
            )

            return render_template("register.html")

        if not phone.isdigit() or len(phone) != 10:
            flash(
                "Enter a valid 10-digit mobile number.",
                "error"
            )

            return render_template("register.html")

        team_size = None

        if team_size_text:
            try:
                team_size = int(team_size_text)

                if team_size < 1 or team_size > 100:
                    raise ValueError

            except ValueError:
                flash(
                    "Team size must be between 1 and 100.",
                    "error"
                )

                return render_template("register.html")

        poster_file = request.files.get("poster")
        payment_file = request.files.get(
            "payment_screenshot"
        )

        poster_filename = None
        payment_filename = None

        try:
            poster_filename = save_uploaded_image(
                poster_file,
                app.config["POSTER_UPLOAD_FOLDER"],
                "poster"
            )

            payment_filename = save_uploaded_image(
                payment_file,
                app.config["PAYMENT_UPLOAD_FOLDER"],
                "payment"
            )

        except ValueError as error:
            flash(str(error), "error")
            return render_template("register.html")

        registration_id = generate_registration_id()

        registration = Registration(
            registration_id=registration_id,
            director_name=director_name,
            email=email,
            phone=phone,
            whatsapp=whatsapp or None,
            city=city,
            team_name=team_name or None,
            producer_name=producer_name or None,
            team_size=team_size,
            film_title=film_title,
            genre=genre,
            language=language,
            duration=duration,
            film_link=film_link or None,
            logline=logline,
            description=description or None,
            poster_filename=poster_filename,
            payment_method=payment_method or None,
            transaction_id=transaction_id or None,
            payment_screenshot_filename=payment_filename,
            payment_status="Pending",
            submission_status="Submitted"
        )

        try:
            db.session.add(registration)
            db.session.commit()

        except Exception as error:
            db.session.rollback()

            app.logger.exception(
                "Registration database error: %s",
                error
            )

            flash(
                "Registration could not be saved. "
                "Please try again.",
                "error"
            )

            return render_template("register.html")

        return render_template(
            "registration_success.html",
            registration_id=registration.registration_id,
            director_name=registration.director_name,
            film_title=registration.film_title,
            team_name=registration.team_name
        )


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)