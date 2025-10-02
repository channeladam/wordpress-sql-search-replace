class SQLUtils:
    def __new__(cls):
        raise TypeError("Cannot instantiate static class SQLUtils")

    @staticmethod
    def decode_sql_string_literal(literal: str) -> str:
        """Decode the contents of a single-quoted SQL literal into raw text."""

        result = []
        i = 0
        length = len(literal)
        escape_map = {
            '0': '\x00',
            'b': '\b',
            'n': '\n',
            'r': '\r',
            't': '\t',
            'Z': '\x1A',
            '\\': '\\',
            "'": "'",
            '"': '"',
        }

        while i < length:
            ch = literal[i]
            if ch == '\\' and i + 1 < length:
                i += 1
                esc = literal[i]
                result.append(escape_map.get(esc, esc))
                i += 1
                continue

            if ch == "'" and i + 1 < length and literal[i + 1] == "'":
                result.append("'")
                i += 2
                continue

            result.append(ch)
            i += 1

        return ''.join(result)


    @staticmethod
    def encode_sql_string_literal(value: str) -> str:
        """Encode raw text so it is safe inside a single-quoted SQL literal."""

        result = []

        for ch in value:
            if ch == '\x00':
                result.append('\\0')
            elif ch == '\x1A':
                result.append('\\Z')
            elif ch == '\b':
                result.append('\\b')
            elif ch == '\n':
                result.append('\\n')
            elif ch == '\r':
                result.append('\\r')
            elif ch == '\\':
                result.append('\\\\')
            elif ch == "'":
                result.append("\\'")
            elif ch == '"':
                result.append('\\"')
            else:
                result.append(ch)

        return ''.join(result)