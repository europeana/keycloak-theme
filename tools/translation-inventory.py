#!/usr/bin/env python3

import re
from pathlib import Path
from zipfile import ZipFile

from translation_common import read_jar_bundles

ROOT = Path(__file__).resolve().parent.parent

ACCOUNT_JAR = ROOT / "keycloak-account-ui.jar"
ACCOUNT_PREFIX = "theme/keycloak.v3/account/messages/"
ASSETS_PREFIX = "theme/keycloak.v3/account/resources/assets/"

PATTERNS = (
    r"""["']([a-zA-Z][\w.-]*)["']""",
)


def extract_keys(text, reference):
    candidates = set()

    for pattern in PATTERNS:
        candidates.update(re.findall(pattern, text))

    return candidates & reference


def main():
    bundles = read_jar_bundles(
        ACCOUNT_JAR, ACCOUNT_PREFIX
    )

    reference = set(bundles["en"])
    inventory = {}

    with ZipFile(ACCOUNT_JAR) as jar:
        for name in sorted(jar.namelist()):
            if not name.startswith(ASSETS_PREFIX):
                continue

            if not name.endswith(".js"):
                continue

            module = Path(name).stem.rsplit("-", 1)[0]
            text = jar.read(name).decode("utf-8")

            keys = extract_keys(text, reference)

            if keys:
                inventory[module] = keys

    print("Account Console translation inventory")
    print("=" * 60)

    for module, keys in sorted(inventory.items()):
        print(f"\n{module} ({len(keys)} keys)")

        for key in sorted(keys):
            print(f"  {key}")

    covered = set().union(*inventory.values())
    remaining = reference - covered

    print("\n" + "=" * 60)
    print(f"Reference keys:     {len(reference)}")
    print(f"Referenced keys:    {len(covered)}")
    print(f"Unidentified keys:  {len(remaining)}")

    print("\nUnidentified keys:")

    for key in sorted(remaining):
        print(f"  {key}")


if __name__ == "__main__":
    main()