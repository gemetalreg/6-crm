from datetime import date


def format_date(d: date) -> str:
    return date.strftime(d, "%Y-%m-%d")


def parse_date(date_str) -> date:
    return date.strptime(date_str, "%Y-%m-%d")