import re

from .php_utils import PHPUtils
from .sql_utils import SQLUtils

def search_replace_in_sql_export_file(input_file_path: str, search: str, replace: str, output_file_path: str):
    """Usage
    # search_replace_in_sql_export_file('path/to/your/sql_export.sql', 'old_value', 'new_value', 'path/to/output.sql')
    """
    # - \\ . matches an escaped character (we do not try to interpret it here)
    # - '' matches escaped single quote via doubling
    # - [^'\\] matches any char except quote or backslash
    # Group(1) is the content inside the quotes without the surrounding quotes
    string_literal_pattern = re.compile(r"'((?:\\.|''|[^'\\])*)'")

    with open(input_file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    serialized_count = 0
    plain_count = 0

    with open(output_file_path, 'w', encoding='utf-8') as file:
        for line_num, line in enumerate(lines, 1):
            original_line = line
            matches = list(string_literal_pattern.finditer(original_line))

            # Build the output line by stitching together outside and inside segments
            output_parts = []
            last_index = 0
            line_serialized_changes = 0
            line_plain_changed = False

            for match in matches:
                # Outside segment before this string literal
                outside = original_line[last_index:match.start()]
                replaced_outside = outside.replace(search, replace)
                if replaced_outside != outside:
                    line_plain_changed = True
                output_parts.append(replaced_outside)

                # Inside the string literal (content only, without quotes)
                inner_sql = match.group(1)
                inner_for_php = SQLUtils.decode_sql_string_literal(inner_sql)

                updated_serialized_data = None
                # Always attempt to process serialized data (this function does its own quick prefilter)
                updated_serialized_data = __search_replace_in_php_serialized_data(inner_for_php, search, replace)

                if updated_serialized_data is not None:
                    # It is serialized.
                    if updated_serialized_data != inner_for_php:
                        inner_sql_updated = SQLUtils.encode_sql_string_literal(updated_serialized_data)
                        line_serialized_changes += 1
                    else:
                        inner_sql_updated = inner_sql
                else:
                    # Not serialized: do a plain-text replacement inside the string literal safely
                    inner_plain_replaced = inner_for_php.replace(search, replace)
                    if inner_plain_replaced != inner_for_php:
                        inner_sql_updated = SQLUtils.encode_sql_string_literal(inner_plain_replaced)
                        line_plain_changed = True
                    else:
                        inner_sql_updated = inner_sql

                # Reconstruct the quoted string literal and append
                output_parts.append("'")
                output_parts.append(inner_sql_updated)
                output_parts.append("'")
                last_index = match.end()

            # Tail after the last match
            tail = original_line[last_index:]
            replaced_tail = tail.replace(search, replace)
            if replaced_tail != tail:
                line_plain_changed = True
            output_parts.append(replaced_tail)

            # Join the parts to get the final line
            processed_line = ''.join(output_parts)

            if line_serialized_changes:
                serialized_count += line_serialized_changes
                print(f"Line {line_num}: Replaced in serialized data ({line_serialized_changes} occurrence(s))")
            if line_plain_changed:
                plain_count += 1
                print(f"Line {line_num}: Replaced in plain text")

            file.write(processed_line)

    print(f"\nTotal replacements: {serialized_count} in serialized data, {plain_count} in plain text")


def __search_replace_in_php_serialized_data(serialized_data, search, replace):
    # Only attempt if the snippet resembles PHP serialization
    if not PHPUtils.is_likely_php_serialized_data(serialized_data):
        return None

    data = PHPUtils.deserialize_php_serialized_data(serialized_data)
    if data is None:
        def _repair_serialized_string_tokens(text: str) -> str:
            token_re = re.compile(r's:(\d+):"')
            i = 0
            out = []
            while i < len(text):
                m = token_re.search(text, i)
                if not m:
                    out.append(text[i:])
                    break

                out.append(text[i:m.start()])

                j = m.end()
                content_chars = []
                escaped = False
                while j < len(text):
                    ch = text[j]
                    if escaped:
                        content_chars.append(ch)
                        escaped = False
                        j += 1
                        continue
                    if ch == '\\':
                        content_chars.append(ch)
                        escaped = True
                        j += 1
                        continue
                    if ch == '"':
                        break
                    content_chars.append(ch)
                    j += 1

                if j >= len(text):
                    out.append(text[m.start():])
                    break

                content = ''.join(content_chars)
                j += 1

                has_semicolon = j < len(text) and text[j] == ';'
                if has_semicolon:
                    j += 1

                updated_content = content.replace(search, replace)
                if 's:' in updated_content:
                    updated_content = _repair_serialized_string_tokens(updated_content)

                updated_len = len(updated_content.encode('utf-8'))
                out.append(f's:{updated_len}:"{updated_content}"')
                if has_semicolon:
                    out.append(';')
                i = j

            return ''.join(out)

        repaired = _repair_serialized_string_tokens(serialized_data)
        if repaired != serialized_data:
            return repaired

        return serialized_data

    def _perform_replacement(text):
        # Handle nested PHP Serialized Data
        if PHPUtils.is_likely_php_serialized_data(text):
            nested = PHPUtils.deserialize_php_serialized_data(text)
            if nested is not None:
                processed = _recursive_search_replace(nested)
                serialized = PHPUtils.serialize_to_php_data(processed)
                if serialized is not None:
                    if serialized == text:
                        return False, text
                    return True, serialized

        replaced_text = text.replace(search, replace)
        if replaced_text != text:
            return True, replaced_text
        return False, text

    def _recursive_search_replace(obj):
        if isinstance(obj, dict):
            return {k: _recursive_search_replace(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [_recursive_search_replace(item) for item in obj]
        elif isinstance(obj, tuple):
            return tuple(_recursive_search_replace(item) for item in obj)
        # Handle php object instances (i.e. phpserialize.phpobject)
        # NOTE: We mutate attributes in-place to preserve the special object type for dumps().
        elif PHPUtils.is_instance_of_php_object(obj):
            try:
                for attr, val in list(obj.__dict__.items()):
                    setattr(obj, attr, _recursive_search_replace(val))
            except Exception:
                # If anything unexpected happens, leave object as-is.
                return obj
            return obj
        elif isinstance(obj, bytes):
            try:
                decoded = obj.decode('utf-8', errors='ignore')
            except Exception:
                return obj

            is_changed, processed_text = _perform_replacement(decoded)
            if not is_changed:
                return obj

            try:
                return processed_text.encode('utf-8')
            except Exception:
                return obj
        elif isinstance(obj, str):
            _, processed_text = _perform_replacement(obj)
            return processed_text
        else:
            return obj

    updated_data = _recursive_search_replace(data)
    serialized_result = PHPUtils.serialize_to_php_data(updated_data)

    if serialized_result is None:
        return None
    if serialized_result == serialized_data:
        return serialized_data
    return serialized_result
