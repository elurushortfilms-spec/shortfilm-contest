import os
import uuid
from datetime import datetime, timezone

from flask import (
    Flask,
    flash,
    render_template,
    request,
    send_file
)
from pymongo import ASCENDING, DESCENDING
from werkzeug.utils import secure_filename

import extensions
from config import Config
from extensions import init_mongodb, mail
from services.email_service import (
    send_registration_confirmation
)
from services.excel_service import (
    create_registrations_excel
)


ALLOWED_IMAGE_EXTENSIONS = {
    "jpg",
    "jpeg",
    "png",
    "webp"
}


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    if not app.config.get("MONGO_URI"):
        raise RuntimeError(
            "MONGO_URI environment variable is missing."
        )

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

    mail.init_app(app)
    init_mongodb(app)

    create_mongodb_indexes(app)
    register_routes(app)

    return app


def create_mongodb_indexes(app):
    """
    Create useful MongoDB indexes.
    """

    registrations = extensions.mongo_db["registrations"]

    registrations.create_index(
        [("registration_id", ASCENDING)],
        unique=True
    )

    registrations.create_index(
        [("email", ASCENDING)]
    )

    registrations.create_index(
        [("transaction_id", ASCENDING)]
    )

    registrations.create_index(
        [("created_at", DESCENDING)]
    )

    app.logger.info(
        "MongoDB indexes created successfully."
    )


def allowed_image(filename):
    """
    Check whether an uploaded file has an allowed extension.
    """

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_IMAGE_EXTENSIONS
    )


def save_uploaded_image(
    uploaded_file,
    upload_folder,
    prefix
):
    """
    Save an uploaded image using a unique filename.
    """

    if not uploaded_file:
        return None

    if not uploaded_file.filename:
        return None

    if not allowed_image(uploaded_file.filename):
        raise ValueError(
            "Only JPG, JPEG, PNG and WEBP images are allowed."
        )

    original_filename = secure_filename(
        uploaded_file.filename
    )

    extension = original_filename.rsplit(
        ".",
        1
    )[1].lower()

    unique_filename = (
        f"{prefix}_{uuid.uuid4().hex}.{extension}"
    )

    complete_path = os.path.join(
        upload_folder,
        unique_filename
    )

    uploaded_file.save(complete_path)

    return unique_filename


def delete_uploaded_file(
    upload_folder,
    filename
):
    """
    Delete an uploaded file if database insertion fails.
    """

    if not filename:
        return

    file_path = os.path.join(
        upload_folder,
        filename
    )

    try:
        if os.path.exists(file_path):
            os.remove(file_path)

    except OSError:
        pass


def generate_registration_id():
    """
    Generate an ID such as SFC-2026-0001.

    This method checks the latest saved registration ID.
    """

    registrations = extensions.mongo_db[
        "registrations"
    ]

    latest_registration = registrations.find_one(
        {},
        sort=[("created_at", DESCENDING)]
    )

    next_number = 1

    if latest_registration:
        previous_registration_id = (
            latest_registration.get(
                "registration_id",
                ""
            )
        )

        try:
            previous_number = int(
                previous_registration_id.rsplit(
                    "-",
                    1
                )[1]
            )

            next_number = previous_number + 1

        except (
            IndexError,
            TypeError,
            ValueError
        ):
            next_number = (
                registrations.count_documents({})
                + 1
            )

    return f"SFC-2026-{next_number:04d}"


def register_routes(app):

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/rules")
    def rules():
        return render_template("rules.html")

    @app.route(
        "/register",
        methods=["GET", "POST"]
    )
    def register():

        if request.method == "GET":
            return render_template("register.html")

        # Personal details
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

        # Team details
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

        # Film details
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

        # Payment details
        payment_method = request.form.get(
            "payment_method",
            ""
        ).strip()

        transaction_id = request.form.get(
            "transaction_id",
            ""
        ).strip()

        # Declarations
        original_work = request.form.get(
            "original_work"
        )

        screening_permission = request.form.get(
            "screening_permission"
        )

        accept_rules = request.form.get(
            "accept_rules"
        )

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
            for field_name, value
            in required_values.items()
            if not value
        ]

        if missing_fields:
            flash(
                "Please complete: "
                + ", ".join(missing_fields),
                "error"
            )

            return render_template(
                "register.html"
            )

        if not (
            original_work
            and screening_permission
            and accept_rules
        ):
            flash(
                "You must accept all declarations.",
                "error"
            )

            return render_template(
                "register.html"
            )

        if (
            not phone.isdigit()
            or len(phone) != 10
        ):
            flash(
                "Enter a valid 10-digit mobile number.",
                "error"
            )

            return render_template(
                "register.html"
            )

        if whatsapp:
            if (
                not whatsapp.isdigit()
                or len(whatsapp) != 10
            ):
                flash(
                    "Enter a valid 10-digit WhatsApp number.",
                    "error"
                )

                return render_template(
                    "register.html"
                )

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

                return render_template(
                    "register.html"
                )

        poster_file = request.files.get(
            "poster"
        )

        payment_file = request.files.get(
            "payment_screenshot"
        )

        poster_filename = None
        payment_filename = None

        try:
            poster_filename = save_uploaded_image(
                poster_file,
                app.config[
                    "POSTER_UPLOAD_FOLDER"
                ],
                "poster"
            )

            payment_filename = save_uploaded_image(
                payment_file,
                app.config[
                    "PAYMENT_UPLOAD_FOLDER"
                ],
                "payment"
            )

        except ValueError as error:
            flash(
                str(error),
                "error"
            )

            return render_template(
                "register.html"
            )

        registration_id = (
            generate_registration_id()
        )

        registration = {
            "registration_id": registration_id,
            "director_name": director_name,
            "email": email,
            "phone": phone,
            "whatsapp": whatsapp or None,
            "city": city,
            "team_name": team_name or None,
            "producer_name": producer_name or None,
            "team_size": team_size,
            "film_title": film_title,
            "genre": genre,
            "language": language,
            "duration": duration,
            "film_link": film_link or None,
            "logline": logline,
            "description": description or None,
            "poster_filename": poster_filename,
            "payment_method": (
                payment_method or None
            ),
            "transaction_id": (
                transaction_id or None
            ),
            "payment_screenshot_filename": (
                payment_filename
            ),
            "payment_status": "Pending",
            "submission_status": "Submitted",
            "email_sent": False,
            "created_at": datetime.now(
                timezone.utc
            ),
            "updated_at": datetime.now(
                timezone.utc
            )
        }

        registrations_collection = (
            extensions.mongo_db[
                "registrations"
            ]
        )

        try:
            insert_result = (
                registrations_collection
                .insert_one(registration)
            )

        except Exception as error:
            app.logger.exception(
                "MongoDB registration error: %s",
                error
            )

            delete_uploaded_file(
                app.config[
                    "POSTER_UPLOAD_FOLDER"
                ],
                poster_filename
            )

            delete_uploaded_file(
                app.config[
                    "PAYMENT_UPLOAD_FOLDER"
                ],
                payment_filename
            )

            flash(
                "Registration could not be saved. "
                "Please try again.",
                "error"
            )

            return render_template(
                "register.html"
            )

        email_sent = (
            send_registration_confirmation(
                registration
            )
        )

        try:
            registrations_collection.update_one(
                {
                    "_id": insert_result.inserted_id
                },
                {
                    "$set": {
                        "email_sent": email_sent,
                        "updated_at": datetime.now(
                            timezone.utc
                        )
                    }
                }
            )

        except Exception as error:
            app.logger.exception(
                "Could not update email status: %s",
                error
            )

        return render_template(
            "registration_success.html",
            registration_id=registration[
                "registration_id"
            ],
            director_name=registration[
                "director_name"
            ],
            film_title=registration[
                "film_title"
            ],
            team_name=registration[
                "team_name"
            ],
            email=registration["email"],
            email_sent=email_sent
        )

    @app.route("/admin/export-excel")
    def export_excel():
        """
        Export MongoDB registrations to Excel.
        """

        registrations_collection = (
            extensions.mongo_db[
                "registrations"
            ]
        )

        registrations = list(
            registrations_collection.find(
                {}
            ).sort(
                "created_at",
                DESCENDING
            )
        )

        excel_file = (
            create_registrations_excel(
                registrations
            )
        )

        current_date = (
            datetime.now()
            .strftime("%Y-%m-%d")
        )

        filename = (
            "shortfilm_registrations_"
            f"{current_date}.xlsx"
        )

        return send_file(
            excel_file,
            as_attachment=True,
            download_name=filename,
            mimetype=(
                "application/"
                "vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )


app = create_app()


if __name__ == "__main__":
    app.run(
        debug=True
    )