import phpserialize
import re

class PHPUtils:
    def __new__(cls):
        raise TypeError("Cannot instantiate static class PHPUtils")

    __LIKELY_SERIALIZED_RE = re.compile(
        r"^\s*(?:"
        r"a:\d+:\{"            # array
        r"|s:\d+:(?:\\\"|\")"    # string (escaped or unescaped opening quote)
        r"|i:-?\d+;"            # integer
        r"|b:[01];"              # boolean
        r"|d:-?\d+(?:\.\d+)?;" # double
        r"|N;"                   # null
        r"|O:\d+:(?:\\\"|\")"    # object (escaped or unescaped opening quote)
        r").*",
        re.DOTALL,
    )

    @staticmethod
    def is_likely_php_serialized_data(text: str) -> bool:
        return bool(PHPUtils.__LIKELY_SERIALIZED_RE.match(text))

    @staticmethod
    def is_instance_of_php_object(obj: object) -> bool:
        return isinstance(obj, phpserialize.phpobject)

    @staticmethod
    def deserialize_php_serialized_data(serialized_data):
        try:
            return phpserialize.loads(
                serialized_data.encode('utf-8'),
                decode_strings=True,
                object_hook=phpserialize.phpobject
            )
        except Exception as e:
            # Debug: show why deserialization failed (first 120 chars only)
            preview = serialized_data[:120].replace('\n', '\\n').replace('\r', '\\r')
            print(f"[debug] phpserialize.loads failed: {e}. Preview: {preview}...")
            return None

    @staticmethod
    def serialize_to_php_data(data):
        try:
            return phpserialize.dumps(data).decode('utf-8')
        except Exception as e:
            print(f"Error serializing data: {e}")
            return None
