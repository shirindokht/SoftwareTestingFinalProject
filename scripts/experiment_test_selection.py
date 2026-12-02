"""Shared selections for the complete and technique experiments."""

from collections import Counter

DATE_METAMORPHIC_FILE = "tests/test_date_metamorphic.py"
DATE_METAMORPHIC_RELATIONS = {
    "test_day_shift_preserves_calendar_distance": 6,
    "test_gregorian_cycle_preserves_day_and_month": 4,
    "test_month_replacement_preserves_day_and_year": 3,
}


def verify_date_metamorphic(node_ids):
    counts = Counter(
        node.split("::", 1)[1].split("[", 1)[0]
        for node in node_ids if node.startswith(f"{DATE_METAMORPHIC_FILE}::")
    )
    if counts != DATE_METAMORPHIC_RELATIONS:
        raise RuntimeError(f"Unexpected Date Converter metamorphic selection: {dict(counts)}")


BASELINE_TEST_FILES = (
    "tests/test_date_category.py",
    "tests/test_date_converter.py",
    DATE_METAMORPHIC_FILE,
    "tests/test_date_pairwise.py",
    "tests/test_quadratic.py",
    "tests/test_quadratic_category.py",
    "tests/test_quadratic_metamorphic.py",
    "tests/test_quadratic_pairwise.py",
)
REFINEMENT_TEST_FILE = "tests/test_quadratic_refinement.py"
REFINED_TEST_FILES = (*BASELINE_TEST_FILES, REFINEMENT_TEST_FILE)
