MAX_DAYS = 30


def is_overdue(age_days: int) -> bool:
    return age_days >= MAX_DAYS
