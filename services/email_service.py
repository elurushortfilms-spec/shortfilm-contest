from flask import current_app, render_template
from flask_mail import Message

from extensions import mail


def send_registration_confirmation(registration):
    """
    Send registration confirmation email.

    Returns:
        True when email is sent successfully.
        False when sending fails.
    """

    subject = (
        "Registration Confirmed - "
        f"{registration.registration_id}"
    )

    html_content = render_template(
        "emails/registration_confirmation.html",
        registration=registration
    )

    text_content = f"""
Hello {registration.director_name},

Your registration for The Short Film Contest Eluru 2026
has been received successfully.

Registration ID: {registration.registration_id}
Film Title: {registration.film_title}
Director: {registration.director_name}
Genre: {registration.genre}
Language: {registration.language}
Payment Status: {registration.payment_status}
Submission Status: {registration.submission_status}

Please keep your registration ID safe.

Regards,
The Short Film Contest Team
""".strip()

    message = Message(
        subject=subject,
        recipients=[registration.email],
        body=text_content,
        html=html_content
    )

    try:
        mail.send(message)

        current_app.logger.info(
            "Confirmation email sent for %s",
            registration.registration_id
        )

        return True

    except Exception as error:
        current_app.logger.exception(
            "Confirmation email failed for %s: %s",
            registration.registration_id,
            error
        )

        return False