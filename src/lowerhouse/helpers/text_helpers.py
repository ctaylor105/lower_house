from typing import Any


def replace_placeholder(text: str, placeholders: dict[str, Any], delimiters: str):
    delimiters = f'{delimiters[0]}{{}}{delimiters[1]}'
    for key, value in placeholders.items():
        text = text.replace(delimiters.format(key), str(value))
    return text
