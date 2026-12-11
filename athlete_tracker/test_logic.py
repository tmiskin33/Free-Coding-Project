# test_logic.py - run with:  python test_logic.py
from datetime import date
from logic import (best_value, progress_percent, format_value, parse_value,
                   month_weeks, week_days, view_range, shift_date)

# Personal records
assert best_value([5.4, 5.2, 5.3], lower_is_better=True) == 5.2      # 40-yard dash
assert best_value([22, 25, 24], lower_is_better=False) == 25         # vertical jump
assert best_value([], lower_is_better=True) is None

# Progress for a sprint (lower is better): 5.40 -> 5.20, goal 5.00 = halfway
assert progress_percent(start=5.40, current=5.20, target=5.00) == 50
# Progress for a jump (higher is better): 20 -> 23, goal 26 = halfway
assert progress_percent(start=20, current=23, target=26) == 50
# Got worse -> 0, passed the goal -> 100, no results yet -> 0
assert progress_percent(start=5.40, current=5.60, target=5.00) == 0
assert progress_percent(start=20, current=30, target=26) == 100
assert progress_percent(start=20, current=None, target=26) == 0

# Display
assert format_value(102, "feet_inches", "in") == "8' 6\""
assert format_value(4.85, "number", "sec") == "4.85 sec"
assert format_value(225.0, "number", "lbs") == "225 lbs"

# Field entry
assert parse_value("8'6", "feet_inches") == 102
assert parse_value("8' 6\"", "feet_inches") == 102
assert parse_value("8'", "feet_inches") == 96
assert parse_value("102", "feet_inches") == 102
assert parse_value("4.85", "number") == 4.85
assert parse_value("  ", "number") is None
try:
    parse_value("fast", "number")
    assert False, "should have raised"
except ValueError:
    pass

# Calendar: Dec 10, 2026 is a Thursday
thu = date(2026, 12, 10)
assert week_days(thu)[0] == date(2026, 12, 6)          # week starts Sunday
assert week_days(thu)[-1] == date(2026, 12, 12)        # ends Saturday
assert week_days(date(2026, 12, 6))[0] == date(2026, 12, 6)  # a Sunday is its own week start
assert view_range("day", thu) == (thu, thu)
assert view_range("week", thu) == (date(2026, 12, 6), date(2026, 12, 12))
assert view_range("month", thu) == (date(2026, 11, 29), date(2027, 1, 2))
assert all(len(week) == 7 for week in month_weeks(thu))
assert shift_date("day", thu, 1) == date(2026, 12, 11)
assert shift_date("week", thu, -1) == date(2026, 12, 3)
assert shift_date("month", thu, 1) == date(2027, 1, 1)       # across the new year
assert shift_date("month", date(2027, 1, 31), -1) == date(2026, 12, 1)
assert shift_date("month", date(2027, 1, 31), 1) == date(2027, 2, 1)  # Jan 31 -> Feb is safe

print("All logic tests passed!")
