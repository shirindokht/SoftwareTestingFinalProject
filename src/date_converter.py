from datetime import datetime
import re


def convert_date(date_string):
    if not isinstance(date_string, str):
        raise ValueError("Date must be a string")

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_string):
        raise ValueError("Invalid date format")

    date = datetime.strptime(date_string, "%Y-%m-%d")

    return date.strftime("%d/%m/%Y")