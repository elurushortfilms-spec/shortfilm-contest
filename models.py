from datetime import datetime, timezone

from extensions import db


class Registration(db.Model):
    __tablename__ = "registrations"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    registration_id = db.Column(
        db.String(30),
        unique=True,
        nullable=False,
        index=True
    )

    director_name = db.Column(
        db.String(120),
        nullable=False
    )

    email = db.Column(
        db.String(150),
        nullable=False,
        index=True
    )

    phone = db.Column(
        db.String(20),
        nullable=False
    )

    whatsapp = db.Column(
        db.String(20),
        nullable=True
    )

    city = db.Column(
        db.String(100),
        nullable=False
    )

    team_name = db.Column(
        db.String(150),
        nullable=True
    )

    producer_name = db.Column(
        db.String(120),
        nullable=True
    )

    team_size = db.Column(
        db.Integer,
        nullable=True
    )

    film_title = db.Column(
        db.String(180),
        nullable=False,
        index=True
    )

    genre = db.Column(
        db.String(80),
        nullable=False
    )

    language = db.Column(
        db.String(80),
        nullable=False
    )

    duration = db.Column(
        db.String(50),
        nullable=False
    )

    film_link = db.Column(
        db.Text,
        nullable=True
    )

    logline = db.Column(
        db.String(300),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    poster_filename = db.Column(
        db.String(255),
        nullable=True
    )

    payment_method = db.Column(
        db.String(80),
        nullable=True
    )

    transaction_id = db.Column(
        db.String(150),
        nullable=True,
        index=True
    )

    payment_screenshot_filename = db.Column(
        db.String(255),
        nullable=True
    )

    payment_status = db.Column(
        db.String(30),
        nullable=False,
        default="Pending"
    )

    submission_status = db.Column(
        db.String(30),
        nullable=False,
        default="Submitted"
    )

    email_sent = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self):
        return (
            f"<Registration "
            f"{self.registration_id} - {self.film_title}>"
        )