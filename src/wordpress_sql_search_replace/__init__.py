import sys
from .sql_export_file_processor import search_replace_in_sql_export_file

def main():
    if len(sys.argv) != 5:
        print("Usage: uv run wordpress-sql-search-replace <input_sql_file_path> <old_value> <new_value> <output_sql_file_path>")
        print("Example: uv run wordpress-sql-search-replace path/to/your/sql-export.sql old_value new_value path/to/output.sql")
        sys.exit(1)

    sql_file_path = sys.argv[1]
    old_value = sys.argv[2]
    new_value = sys.argv[3]
    output_file_path = sys.argv[4]

    print(f"Input file: {sql_file_path}")
    print(f"Replacing '{old_value}' with '{new_value}'")
    print(f"Output file: {output_file_path}")

    search_replace_in_sql_export_file(sql_file_path, old_value, new_value, output_file_path)

    print("Search and replace completed")
