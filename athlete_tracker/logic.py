# logic.py - the small math helpers. No database or web code here, so it is easy to test.


def best_value(values, lower_is_better):
    """Return the personal record: smallest number for times, biggest for jumps/lifts."""
    if not values:
        return None
    if lower_is_better:
        return min(values)
    return max(values)


def progress_percent(start, current, target):
    """How far from the start value to the target value the athlete has come, 0 to 100.

    The same formula works for sprints (numbers go down) and jumps (numbers go up),
    because (current - start) and (target - start) both flip sign together.
    """
    if current is None:
        return 0
    if target == start:
        return 100
    percent = (current - start) / (target - start) * 100
    percent = max(0, min(100, percent))   # keep it between 0 and 100
    return round(percent)


def format_value(value, display_format, unit):
    """Turn a stored number into text, e.g. 102 -> 8' 6"  or  4.85 -> 4.85 sec."""
    if value is None:
        return "-"
    if display_format == "feet_inches":
        feet = int(value // 12)
        inches = value - feet * 12
        return f"{feet}' {inches:g}\""
    return f"{value:g} {unit}"


def parse_value(text, display_format):
    """Turn what the trainer typed into a number. Accepts 8'6 for feet/inches tests.

    Returns None for an empty box. Raises ValueError if it can't be read.
    """
    text = text.strip().replace('"', "")
    if text == "":
        return None
    if display_format == "feet_inches" and "'" in text:
        feet, inches = text.split("'", 1)
        inches = inches.strip() or "0"
        return float(feet) * 12 + float(inches)
    return float(text)
