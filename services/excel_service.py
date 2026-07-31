from io import BytesIO
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


def create_registrations_excel(registrations):
    """
    Create an Excel workbook containing all contest registrations.

    Returns:
        BytesIO: Excel file stored in memory.
    """

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Registrations"

    # Title
    worksheet.merge_cells("A1:W1")

    title_cell = worksheet["A1"]
    title_cell.value = "THE SHORT FILM CONTEST – REGISTRATIONS"
    title_cell.font = Font(
        bold=True,
        size=18,
        color="F4C66A"
    )
    title_cell.fill = PatternFill(
        fill_type="solid",
        fgColor="111111"
    )
    title_cell.alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    worksheet.row_dimensions[1].height = 32

    # Headers
    headers = [
        "S.No",
        "Registration ID",
        "Director Name",
        "Email",
        "Phone",
        "WhatsApp",
        "City",
        "Team Name",
        "Producer Name",
        "Team Size",
        "Film Title",
        "Genre",
        "Language",
        "Duration",
        "Film Link",
        "Logline",
        "Description",
        "Poster Filename",
        "Payment Method",
        "Transaction ID",
        "Payment Screenshot",
        "Payment Status",
        "Submission Status",
        "Email Sent",
        "Registered Date"
    ]

    header_row = 3

    header_fill = PatternFill(
        fill_type="solid",
        fgColor="D99A31"
    )

    header_font = Font(
        bold=True,
        color="111111"
    )

    thin_border = Border(
        left=Side(style="thin", color="B7893D"),
        right=Side(style="thin", color="B7893D"),
        top=Side(style="thin", color="B7893D"),
        bottom=Side(style="thin", color="B7893D")
    )

    for column_number, header in enumerate(headers, start=1):
        cell = worksheet.cell(
            row=header_row,
            column=column_number,
            value=header
        )

        cell.fill = header_fill
        cell.font = header_font
        cell.border = thin_border
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True
        )

    worksheet.row_dimensions[header_row].height = 35

    # Registration data
    for serial_number, registration in enumerate(
        registrations,
        start=1
    ):
        row_number = header_row + serial_number

        created_at = registration.created_at

        if created_at:
            created_at = created_at.strftime(
                "%d-%m-%Y %I:%M %p"
            )

        row_data = [
            serial_number,
            registration.registration_id,
            registration.director_name,
            registration.email,
            registration.phone,
            registration.whatsapp or "",
            registration.city,
            registration.team_name or "",
            registration.producer_name or "",
            registration.team_size or "",
            registration.film_title,
            registration.genre,
            registration.language,
            registration.duration,
            registration.film_link or "",
            registration.logline,
            registration.description or "",
            registration.poster_filename or "",
            registration.payment_method or "",
            registration.transaction_id or "",
            registration.payment_screenshot_filename or "",
            registration.payment_status,
            registration.submission_status,
            "Yes" if registration.email_sent else "No",
            created_at or ""
        ]

        for column_number, value in enumerate(
            row_data,
            start=1
        ):
            cell = worksheet.cell(
                row=row_number,
                column=column_number,
                value=value
            )

            cell.border = thin_border
            cell.alignment = Alignment(
                vertical="top",
                wrap_text=True
            )

            if serial_number % 2 == 0:
                cell.fill = PatternFill(
                    fill_type="solid",
                    fgColor="FFF6E5"
                )

    # Freeze title and header
    worksheet.freeze_panes = "A4"

    # Add filters
    worksheet.auto_filter.ref = (
        f"A{header_row}:"
        f"{get_column_letter(len(headers))}"
        f"{header_row + len(registrations)}"
    )

    # Column widths
    column_widths = {
        "A": 8,
        "B": 20,
        "C": 24,
        "D": 30,
        "E": 16,
        "F": 16,
        "G": 18,
        "H": 24,
        "I": 24,
        "J": 12,
        "K": 28,
        "L": 17,
        "M": 15,
        "N": 15,
        "O": 38,
        "P": 45,
        "Q": 45,
        "R": 28,
        "S": 20,
        "T": 25,
        "U": 28,
        "V": 18,
        "W": 20,
        "X": 14,
        "Y": 24
    }

    for column_letter, width in column_widths.items():
        worksheet.column_dimensions[column_letter].width = width

    # Status-based sheets
    create_status_sheet(
        workbook,
        registrations,
        "Payment Pending",
        lambda item: item.payment_status == "Pending"
    )

    create_status_sheet(
        workbook,
        registrations,
        "Payment Verified",
        lambda item: item.payment_status == "Verified"
    )

    create_status_sheet(
        workbook,
        registrations,
        "Approved Films",
        lambda item: item.submission_status == "Approved"
    )

    create_status_sheet(
        workbook,
        registrations,
        "Shortlisted",
        lambda item: item.submission_status == "Shortlisted"
    )

    # Save into memory
    excel_file = BytesIO()
    workbook.save(excel_file)
    excel_file.seek(0)

    return excel_file


def create_status_sheet(
    workbook,
    registrations,
    sheet_name,
    condition
):
    worksheet = workbook.create_sheet(title=sheet_name)

    headers = [
        "Registration ID",
        "Director Name",
        "Film Title",
        "Email",
        "Phone",
        "City",
        "Payment Status",
        "Submission Status"
    ]

    matching_registrations = [
        registration
        for registration in registrations
        if condition(registration)
    ]

    header_fill = PatternFill(
        fill_type="solid",
        fgColor="D99A31"
    )

    for column_number, header in enumerate(headers, start=1):
        cell = worksheet.cell(
            row=1,
            column=column_number,
            value=header
        )

        cell.font = Font(
            bold=True,
            color="111111"
        )

        cell.fill = header_fill

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    for row_number, registration in enumerate(
        matching_registrations,
        start=2
    ):
        row_data = [
            registration.registration_id,
            registration.director_name,
            registration.film_title,
            registration.email,
            registration.phone,
            registration.city,
            registration.payment_status,
            registration.submission_status
        ]

        for column_number, value in enumerate(
            row_data,
            start=1
        ):
            worksheet.cell(
                row=row_number,
                column=column_number,
                value=value
            )

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = (
        f"A1:H{max(1, len(matching_registrations) + 1)}"
    )

    widths = [20, 25, 28, 30, 16, 18, 18, 20]

    for column_number, width in enumerate(widths, start=1):
        column_letter = get_column_letter(column_number)
        worksheet.column_dimensions[column_letter].width = width