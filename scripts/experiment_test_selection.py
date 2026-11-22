"""Test files in the archived complete baseline and its quadratic refinement."""

BASELINE_TEST_FILES = (
    "tests/test_date_category.py",
    "tests/test_date_converter.py",
    "tests/test_date_metamorphic.py",
    "tests/test_date_pairwise.py",
    "tests/test_quadratic.py",
    "tests/test_quadratic_category.py",
    "tests/test_quadratic_metamorphic.py",
    "tests/test_quadratic_pairwise.py",
)
REFINEMENT_TEST_FILE = "tests/test_quadratic_refinement.py"
REFINED_TEST_FILES = (*BASELINE_TEST_FILES, REFINEMENT_TEST_FILE)
