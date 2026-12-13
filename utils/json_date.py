from datetime import date, datetime


def format_date(d: date) -> str:
    return date.strftime(d, "%Y-%m-%d")


def parse_date(date_str) -> date:
    return datetime.strptime(date_str, "%Y-%m-%d").date()