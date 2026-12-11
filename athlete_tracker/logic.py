# logic.py - the small math helpers. No database or web code here, so it is easy to test.
import calendar
from datetime import date, timedelta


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


# ---------- calendar helpers (weeks start on Sunday) ----------

def month_weeks(d):
    """All the weeks shown in d's month grid, as lists of 7 dates (includes edge days of other months)."""
    return calendar.Calendar(firstweekday=6).monthdatescalendar(d.year, d.month)


def week_days(d):
    """The 7 dates (Sunday to Saturday) of the week that contains d."""
    sunday = d - timedelta(days=(d.weekday() + 1) % 7)
    return [sunday + timedelta(days=i) for i in range(7)]


def view_range(view, d):
    """First and last date shown on screen for a month, week, or day view."""
    if view == "day":
        return d, d
    if view == "week":
        days = week_days(d)
    else:
        weeks = month_weeks(d)
        days = [weeks[0][0], weeks[-1][-1]]
    return days[0], days[-1]


def shift_date(view, d, step):
    """Move back (step=-1) or forward (step=1) by one day, week, or month."""
    if view == "day":
        return d + timedelta(days=step)
    if view == "week":
        return d + timedelta(weeks=step)
    # month: jump to the 1st so Jan 31 -> Feb works
    month_index = d.month - 1 + step
    return date(d.year + month_index // 12, month_index % 12 + 1, 1)
