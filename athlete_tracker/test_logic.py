# test_logic.py - run with:  python test_logic.py
from logic import best_value, progress_percent, format_value, parse_value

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

print("All logic tests passed!")
