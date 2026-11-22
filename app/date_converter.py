import re
from datetime import datetime


def convert_date(date_string):
    """Parse a strict Gregorian YYYY-MM-DD date and format it as DD/MM/YYYY."""
    if not isinstance(date_string, str):
        raise ValueError("Date must be a string")

    # strptime alone accepts some fields without their required padding.
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date_string):
        raise ValueError("Invalid date format")

    try:
        date = datetime.strptime(date_string, "%Y-%m-%d")
    except ValueError as error:
        raise ValueError("Invalid calendar date") from error

    # Explicit widths keep years below 1000 padded across platforms.
    return f"{date.day:02d}/{date.month:02d}/{date.year:04d}"
