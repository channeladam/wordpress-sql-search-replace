from pathlib import Path
import tempfile
import difflib

from wordpress_sql_search_replace.sql_export_file_processor import search_replace_in_sql_export_file

DATA_DIR = Path(__file__).parent / "data"


def __run_replacement_test(input_filename: str, expected_filename: str) -> None:
    input_path = DATA_DIR / input_filename
    expected_path = DATA_DIR / expected_filename

    with tempfile.TemporaryDirectory() as tmp_dir:
        output_path = Path(tmp_dir) / "output-".join([input_filename, ".sql"])
        search_replace_in_sql_export_file(
            str(input_path),
            "test.",
            "staging.",
            str(output_path),
        )
        result = output_path.read_text(encoding="utf-8")

    expected = expected_path.read_text(encoding="utf-8")

    # print(f"**** Result: {result}")

    if result != expected:
        diff = "\n".join(
            difflib.unified_diff(
                expected.splitlines(),
                result.splitlines(),
                fromfile=str(expected_path),
                tofile="generated",
                lineterm="",
                n=2,
            )
        )
        raise AssertionError(f"Output mismatch for {input_filename}\n{diff}")


def test_simple_dataset():
    __run_replacement_test("input-simple.sql", "expected-output-simple.sql")

def test_nested_dataset():
    __run_replacement_test("input-nested.sql", "expected-output-nested.sql")

def test_nested_2_dataset():
    __run_replacement_test("input-nested-2.sql", "expected-output-nested-2.sql")
