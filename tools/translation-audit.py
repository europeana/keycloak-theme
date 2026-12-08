#!/usr/bin/env python3

import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent.parent

BASE_JAR = ROOT / "keycloak-themes.jar"
ACCOUNT_JAR = ROOT / "keycloak-account-ui.jar"

BASE_PREFIX = "theme/base/account/messages/"
ACCOUNT_PREFIX = "theme/keycloak.v3/account/messages/"
CUSTOM_DIR = ROOT / "theme/account/messages"


def property_keys(text):
    """Extract keys from Java properties files."""
    keys = set()
    continuation = False

    for line in text.splitlines():
        stripped = line.lstrip(" \t\f")

        if not continuation:
            if not stripped or stripped.startswith(("#", "!")):
                continue

            match = re.match(
                r"((?:\\.|[^\\\s=:])+)", stripped
            )
            if match:
                keys.add(match.group(1))

        trailing = len(line) - len(line.rstrip("\\"))
        continuation = trailing % 2 == 1

    return keys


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
                bundles[locale] = property_keys(text)

    return bundles


def read_custom_bundles(directory):
    bundles = {}

    for path in directory.glob("messages_*.properties"):
        locale = path.stem.removeprefix("messages_")
        text = path.read_text(encoding="utf-8-sig")
        bundles[locale] = property_keys(text)

    return bundles


def main():
    base = read_jar_bundles(BASE_JAR, BASE_PREFIX)
    account = read_jar_bundles(ACCOUNT_JAR, ACCOUNT_PREFIX)
    custom = read_custom_bundles(CUSTOM_DIR)

    reference = account["en"]

    print("Account Console translation audit")
    print("=" * 66)

    print(
        f"{'Locale':<10}"
        f"{'Base':>8}"
        f"{'v3':>8}"
        f"{'Custom':>10}"
        f"{'Missing v3':>14}"
        f"{'Uncovered':>14}"
    )
    print("-" * 66)

    for locale in sorted(custom):
        base_keys = base.get(locale, set())
        account_keys = account.get(locale, set())
        custom_keys = custom[locale]

        missing = reference - account_keys
        uncovered = reference - (
            base_keys | account_keys | custom_keys
        )

        print(
            f"{locale:<10}"
            f"{len(base_keys):>8}"
            f"{len(account_keys):>8}"
            f"{len(custom_keys):>10}"
            f"{len(missing):>14}"
            f"{len(uncovered):>14}"
        )

    print("-" * 66)
    print(f"Supported locales: {len(custom)}")
    print(f"English v3 reference keys: {len(reference)}")


if __name__ == "__main__":
    main()
