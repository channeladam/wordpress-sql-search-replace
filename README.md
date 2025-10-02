# WordPress SQL Search and Replace

## Overview

This program will take a SQL file (exported from myPhpAdmin) and replace all occurrences of a given old value with a new value.
It correctly handles replacements both within and outside of PHP Serialization data (as is used in the wp_options table).

It is useful to help with:
- migrating a WordPress site from one subdomain URL to another
- migrating a WordPress site from one database table prefix to another.


## License
Before accessing the content in this repository, please review [the license](LICENSE.md) with restrictions for commercial usage.


## Usage

`uv run wordpress-sql-search-replace <input_sql_file_path> <old_value> <new_value> <output_sql_file_path>`

### Examples
 
- `uv run wordpress-sql-search-replace path/to/sql_export.sql oldvalue newvalue path/to/output.sql`

Replace a domain name and then a database table prefix:
- `uv run wordpress-sql-search-replace ./test-data/all-data-to-migrate.sql test.mydomain.com.au staging.mydomain.com.au ./test-data/all-data-to-import-temp.sql`
- `uv run wordpress-sql-search-replace ./test-data/all-data-to-import-temp.sql wp_ AB9CD8EF_ ./test-data/all-data-to-import.sql`


## Testing

Manual Testing:
- `uv run wordpress-sql-search-replace ./test-data/input-simple.sql test.mydomain.com.au staging.mydomain.com.au ./test-data/output-simple.sql`
- `uv run wordpress-sql-search-replace ./test-data/input-nested.sql test.mydomain.com.au staging.mydomain.com.au ./test-data/output-nested.sql`

Those same manual tests are also automated with PyTest -> `./run-tests.sh`
