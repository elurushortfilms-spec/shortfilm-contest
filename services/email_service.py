from flask import current_app, render_template
from flask_mail import Message

from extensions import mail


def send_registration_confirmation(registration):
    """
    Send a confirmation email after successful registration.

    Args:
        registration: MongoDB registration dictionary.

    Returns:
        bool: True when sent successfully, otherwise False.
    """

    registration_id = registration.get(
        "registration_id",
        ""
    )

    director_name = registration.get(
        "director_name",
        "Participant"
    )

    film_title = registration.get(
        "film_title",
        ""
    )

    recipient_email = registration.get(
        "email",
        ""
    )

    subject = (
        "Registration Confirmed - "
        f"{registration_id}"
    )

    text_content = f"""
Hello {director_name},

Your registration for The Short Film Contest Eluru 2026
has been received successfully.

Registration ID: {registration_id}
Film Title: {film_title}
Genre: {registration.get("genre", "")}
Language: {registration.get("language", "")}
Payment Status: {registration.get("payment_status", "Pending")}
Submission Status: {registration.get("submission_status", "Submitted")}

Please keep your registration ID safe.

Regards,
The Short Film Contest Team
""".strip()

    html_content = render_template(
        "emails/registration_confirmation.html",
        registration=registration
    )

    message = Message(
        subject=subject,
        recipients=[recipient_email],
        body=text_content,
        html=html_content
    )

    try:
        mail.send(message)

        current_app.logger.info(
            "Confirmation email sent for %s",
            registration_id
        )

        return True

    except Exception as error:
        current_app.logger.exception(
            "Confirmation email failed for %s: %s",
            registration_id,
            error
        )

        return False