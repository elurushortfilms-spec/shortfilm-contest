from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import (
    Alignment,
    Border,
    Font,
    PatternFill,
    Side
)
from openpyxl.utils import get_column_letter


HEADERS = [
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


def format_datetime(value):
    if not value:
        return ""

    try:
        return value.strftime(
            "%d-%m-%Y %I:%M %p"
        )
    except (AttributeError, ValueError):
        return str(value)


def registration_row(registration, serial_number):
    return [
        serial_number,
        registration.get("registration_id", ""),
        registration.get("director_name", ""),
        registration.get("email", ""),
        registration.get("phone", ""),
        registration.get("whatsapp") or "",
        registration.get("city", ""),
        registration.get("team_name") or "",
        registration.get("producer_name") or "",
        registration.get("team_size") or "",
        registration.get("film_title", ""),
        registration.get("genre", ""),
        registration.get("language", ""),
        registration.get("duration", ""),
        registration.get("film_link") or "",
        registration.get("logline", ""),
        registration.get("description") or "",
        registration.get("poster_filename") or "",
        registration.get("payment_method") or "",
        registration.get("transaction_id") or "",
        registration.get(
            "payment_screenshot_filename"
        ) or "",
        registration.get(
            "payment_status",
            "Pending"
        ),
        registration.get(
            "submission_status",
            "Submitted"
        ),
        (
            "Yes"
            if registration.get("email_sent")
            else "No"
        ),
        format_datetime(
            registration.get("created_at")
        )
    ]


def apply_header_style(worksheet, row_number):
    header_fill = PatternFill(
        fill_type="solid",
        fgColor="D99A31"
    )

    header_font = Font(
        bold=True,
        color="111111"
    )

    border = Border(
        left=Side(style="thin", color="B7893D"),
        right=Side(style="thin", color="B7893D"),
        top=Side(style="thin", color="B7893D"),
        bottom=Side(style="thin", color="B7893D")
    )

    for cell in worksheet[row_number]:
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True
        )


def apply_column_widths(worksheet):
    widths = {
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

    for column_letter, width in widths.items():
        worksheet.column_dimensions[
            column_letter
        ].width = width


def create_main_sheet(workbook, registrations):
    worksheet = workbook.active
    worksheet.title = "Registrations"

    worksheet.merge_cells("A1:Y1")

    title_cell = worksheet["A1"]
    title_cell.value = (
        "THE SHORT FILM CONTEST - REGISTRATIONS"
    )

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

    header_row = 3

    for column_number, header in enumerate(
        HEADERS,
        start=1
    ):
        worksheet.cell(
            row=header_row,
            column=column_number,
            value=header
        )

    apply_header_style(
        worksheet,
        header_row
    )

    worksheet.row_dimensions[
        header_row
    ].height = 35

    thin_border = Border(
        left=Side(style="thin", color="D4B06A"),
        right=Side(style="thin", color="D4B06A"),
        top=Side(style="thin", color="D4B06A"),
        bottom=Side(style="thin", color="D4B06A")
    )

    alternate_fill = PatternFill(
        fill_type="solid",
        fgColor="FFF6E5"
    )

    for serial_number, registration in enumerate(
        registrations,
        start=1
    ):
        row_number = header_row + serial_number

        values = registration_row(
            registration,
            serial_number
        )

        for column_number, value in enumerate(
            values,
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
                cell.fill = alternate_fill

    worksheet.freeze_panes = "A4"

    final_row = max(
        header_row,
        header_row + len(registrations)
    )

    worksheet.auto_filter.ref = (
        f"A{header_row}:Y{final_row}"
    )

    apply_column_widths(worksheet)


def create_status_sheet(
    workbook,
    registrations,
    sheet_name,
    condition
):
    worksheet = workbook.create_sheet(
        title=sheet_name
    )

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

    matching = [
        registration
        for registration in registrations
        if condition(registration)
    ]

    for column_number, header in enumerate(
        headers,
        start=1
    ):
        worksheet.cell(
            row=1,
            column=column_number,
            value=header
        )

    apply_header_style(worksheet, 1)

    for row_number, registration in enumerate(
        matching,
        start=2
    ):
        values = [
            registration.get(
                "registration_id",
                ""
            ),
            registration.get(
                "director_name",
                ""
            ),
            registration.get(
                "film_title",
                ""
            ),
            registration.get("email", ""),
            registration.get("phone", ""),
            registration.get("city", ""),
            registration.get(
                "payment_status",
                "Pending"
            ),
            registration.get(
                "submission_status",
                "Submitted"
            )
        ]

        for column_number, value in enumerate(
            values,
            start=1
        ):
            worksheet.cell(
                row=row_number,
                column=column_number,
                value=value
            )

    worksheet.freeze_panes = "A2"

    final_row = max(
        1,
        len(matching) + 1
    )

    worksheet.auto_filter.ref = (
        f"A1:H{final_row}"
    )

    widths = [
        20,
        25,
        28,
        30,
        16,
        18,
        18,
        20
    ]

    for column_number, width in enumerate(
        widths,
        start=1
    ):
        column_letter = get_column_letter(
            column_number
        )

        worksheet.column_dimensions[
            column_letter
        ].width = width


def create_registrations_excel(registrations):
    workbook = Workbook()

    create_main_sheet(
        workbook,
        registrations
    )

    create_status_sheet(
        workbook,
        registrations,
        "Payment Pending",
        lambda item: item.get(
            "payment_status"
        ) == "Pending"
    )

    create_status_sheet(
        workbook,
        registrations,
        "Payment Verified",
        lambda item: item.get(
            "payment_status"
        ) == "Verified"
    )

    create_status_sheet(
        workbook,
        registrations,
        "Approved Films",
        lambda item: item.get(
            "submission_status"
        ) == "Approved"
    )

    create_status_sheet(
        workbook,
        registrations,
        "Shortlisted",
        lambda item: item.get(
            "submission_status"
        ) == "Shortlisted"
    )

    excel_file = BytesIO()

    workbook.save(excel_file)
    excel_file.seek(0)

    return excel_file