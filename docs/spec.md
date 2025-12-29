# Specification

## Overview

This program will take a SQL file (exported from myPhpAdmin) and replace all occurrences of a given old value with a new value.
It specifically correctly handles PHP Serialization data - as is done in the wp_options table.


## Input File Format

- The input file is a `.sql` file, containing SQL syntax.
- The input file has many SQL statements and SQL comments.
- SQL Statements can be split over multiple lines.
- SQL INSERT statements can have multiple rows of values to be inserted (using the VALUES syntax).
- Within the block of multiple lines for an INSERT statement, a single database row to be inserted is only ever on a single line - that single row of data never spans more than one line in the input file.


## High-Level Logic

At a high level, there are 3 main steps for processing the input file:
1. Detect lines in the file for database row values being inserted, and parse data for each column.
2. Replace values.
3. Output the file.


## Low-Level Logic

The input file path, old value, new value and output file path are given as command line parameters.

Step 1 - Database Row Data Detection:
1. Parse the input file line by line and detect single-line or multi-line INSERT statements.
2. Parse the INSERT statements and detect the row values being inserted.
3. Parse the row values being inserted into values for each column.

Step 2 - Replace text within each column:
1. If the column value follows the format of PHP Serialization data:
  - deserialize the data - using the phpserialize library.
    - Note: the deserialized data may directly contain other serialized data that you will need to repeatedly deserialize.
    - Note: the deserialized data may directly contain other mark up/down language data that then contains nested serialized data that needs to be deserialized.
  - replace the old value with the new value.
  - re-serialize the data - using the phpserialize library.
  - NOTE: Serializing with the phpserialize library will automatically handle updating the string lengths. 
2. Else if the column value does not follow the format of PHP Serialization data:
  - replace the old value with the new value.

Step 3 - Output the file:
1. Output the entire contents with the replaced and re-serialised data to the output file.


## Testing

Ensure that the output file:
1. is a valid SQL file
2. contains the same number of rows as the input file
3. the only characters that changed are the old value and the new value and if the old value was within a block of PHP Serialization, that the string length was updated.
4. no other special characters or whitespace characters should be changed.

A simple sample input file is `test-data/input-simple.sql` and the expected output for that is `test-data/expected-output-simple.sql` when run with the old value being `test.` and the new value being `staging.`.A sample input file is `test-data/input-simple.sql` and the expected output for that is `test-data/expected-output-simple.sql` when run with the old value being `test.` and the new value being `staging.`.
A nested sample input file is `test-data/input-nested.sql` and the expected output for that is `test-data/expected-output-nested.sql` when run with the old value being `test.` and the new value being `staging.`.

