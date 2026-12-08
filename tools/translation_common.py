import re
from zipfile import ZipFile

def unescape(value):
    escapes = {
        "t": "\t",
        "n": "\n",
        "r": "\r",
        "f": "\f",
    }

    def replace(match):
        token = match.group(1)

        if token.startswith("u") and len(token) == 5:
            return chr(int(token[1:], 16))

        return escapes.get(token, token)

    return re.sub(
        r"\\(u[0-9a-fA-F]{4}|.)",
        replace,
        value
    )

def logical_lines(text):
    pending = None

    for line in re.split(r"\r\n|\n|\r", text):
        line = line.lstrip(" \t\f")

        if pending is None:
            if not line or line.startswith(("#", "!")):
                continue
            pending = line
        else:
            pending += line

        trailing = len(pending) - len(pending.rstrip("\\"))

        if trailing % 2:
            pending = pending[:-1]
        else:
            yield pending
            pending = None

    if pending is not None:
        yield pending


def parse_properties(text):
    properties = {}

    for line in logical_lines(text):
        match = re.match(
            r"((?:\\.|[^\\ \t\f=:])+)(.*)",
            line
        )

        if not match:
            continue

        key, remainder = match.groups()
        remainder = remainder.lstrip(" \t\f")

        if remainder.startswith(("=", ":")):
            remainder = remainder[1:].lstrip(" \t\f")

        properties[unescape(key)] = unescape(remainder)

    return properties


# ------------------------------------------------------------
# Bundle loading
# ------------------------------------------------------------

def read_jar_bundles(jar_path, prefix):
    bundles = {}

    with ZipFile(jar_path) as jar:
        for name in jar.namelist():
            if not name.startswith(prefix):
                continue

            filename = name[len(prefix):]
            match = re.fullmatch(
                r"messages_(.+)\.properties", filename
            )

            if match:
                locale = match.group(1)
                text = jar.read(name).decode("utf-8-sig")
                bundles[locale] = parse_properties(text)

    return bundles


def read_custom_bundles(directory):
    bundles = {}

    for path in directory.glob("messages_*.properties"):
        locale = path.stem.removeprefix("messages_")
        text = path.read_text(encoding="utf-8-sig")
        bundles[locale] = parse_properties(text)

    return bundles


# ------------------------------------------------------------
# Placeholder analysis
# ------------------------------------------------------------

def placeholders(value):
    if value is None:
        return set()

    return set(re.findall(
        r"\{\{[^{}]+\}\}"
        r"|\{\d+(?:,[^{}]+)?\}"
        r"|</?\d+>",
        value
    ))

def convert_messageformat_placeholders(value):
    converted = re.sub(
        r"(?<!\{)\{(\d+)\}(?!\})",
        lambda match: "{{" + match.group(1) + "}}",
        value,
    )

    remainder = re.sub(r"\{\{\d+\}\}", "", converted)

    if "{" in remainder or "}" in remainder:
        raise ValueError("Unsupported placeholder syntax")

    return converted

def placeholder_status(old, new):
    if new is None:
        return "N/A"

    old_tokens = placeholders(old)
    new_tokens = placeholders(new)

    if old_tokens == new_tokens:
        return "OK"

    return "REVIEW"


def escape_property_value(value):
    value = (
        value.replace("\\", "\\\\")
        .replace("\t", "\\t")
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\f", "\\f")
    )

    if value.startswith(" "):
        value = "\\" + value

    return value


def serialize_properties(properties):
    return "".join(
        f"{key}={escape_property_value(value)}\n"
        for key, value in sorted(properties.items())
    )
