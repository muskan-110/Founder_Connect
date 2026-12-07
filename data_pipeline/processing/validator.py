from email_validator import EmailNotValidError, validate_email


def validate_email_syntax(value: str) -> bool:
    try:
        validate_email(value, check_deliverability=False)
        return True
    except EmailNotValidError:
        return False
