#!/usr/bin/env python3

import argparse
import csv
from pathlib import Path

from translation_common import (
    read_jar_bundles,
    read_custom_bundles,
    placeholder_status,
)

ROOT = Path(__file__).resolve().parent.parent

BASE_JAR = ROOT / "keycloak-themes.jar"
ACCOUNT_JAR = ROOT / "keycloak-account-ui.jar"

BASE_PREFIX = "theme/base/account/messages/"
ACCOUNT_PREFIX = "theme/keycloak.v3/account/messages/"
CUSTOM_DIR = ROOT / "theme/account/messages"


# ------------------------------------------------------------
# Coverage report
# ------------------------------------------------------------

def coverage_report(base, account, custom):
    reference = set(account["en"])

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
        base_keys = set(base.get(locale, {}))
        account_keys = set(account.get(locale, {}))
        custom_keys = set(custom[locale])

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

# ------------------------------------------------------------
# Candidate mappings for renamed keys
# ------------------------------------------------------------

RENAMED_KEYS = {
    "personalInfoSidebarTitle": "personalInfo",
    "accountSecuritySidebarTitle": "accountSecurity",
    "signingInSidebarTitle": "signingIn",
    "deviceActivitySidebarTitle": "deviceActivity",
    "signingInSubMessage": "signingInDescription",
    "removeButton": "removeAccess",
    "confirmButton": "confirm",
    "policy": "privacyPolicy",
    "selectLocale": "selectALocale",
    "applicationsPageTitle": "applications",
    "applicationsPageSubTitle": "applicationsIntroMessage",
    "doDelete": "delete",
    "startedAt": "started",
    "expiresAt": "expires",
}


# ------------------------------------------------------------
# Key-level migration inventory
# ------------------------------------------------------------

def compare_keys(base, account, custom):
    rows = []

    for key, old_value in sorted(custom.items()):
        base_value = base.get(key)
        v3_value = account.get(key)

        target_key = key
        target_value = v3_value

        if key in RENAMED_KEYS and RENAMED_KEYS[key] in account:
            target_key = RENAMED_KEYS[key]
            target_value = account[target_key]
            status = "RENAME CANDIDATE"

        elif v3_value is not None:
            if old_value == v3_value:
                status = "IDENTICAL"
            else:
                status = "DIFFERENT"

        elif base_value is not None:
            target_value = base_value
            status = "BASE ONLY"

        else:
            status = "NO MATCH"
            target_key = ""

        rows.append({
            "Legacy key": key,
            "Europeana value": old_value,
            "Base value": base_value,
            "v3 value": v3_value,
            "Target key": target_key,
            "Target value": target_value,
            "Status": status,
            "Placeholders": placeholder_status(
                old_value, target_value
            ),
        })

    return rows


def comparison_report(rows, locale):
    print()
    print(f"Legacy key comparison ({locale})")
    print("=" * 100)

    print(
        f"{'Legacy key':<34}"
        f"{'Status':<20}"
        f"{'Placeholders':<14}"
        f"Target key"
    )
    print("-" * 100)

    for row in rows:
        print(
            f"{row['Legacy key']:<34}"
            f"{row['Status']:<20}"
            f"{row['Placeholders']:<14}"
            f"{row['Target key']}"
        )

    print("-" * 100)

    for status in sorted({row["Status"] for row in rows}):
        count = sum(row["Status"] == status for row in rows)
        print(f"{status:<20} {count:>4}")

    reviews = sum(
        row["Placeholders"] == "REVIEW" for row in rows
    )

    print(f"{'Placeholder reviews':<20} {reviews:>4}")
    print(f"{'Total legacy keys':<20} {len(rows):>4}")


def write_csv(rows, path):
    if not rows:
        return

    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0])
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nCSV report written to {path}")


# ------------------------------------------------------------
# Entry point
# ------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Audit Account Console translations"
    )
    parser.add_argument(
        "--locale",
        default="en",
        help="Locale for key comparison (default: en)"
    )
    parser.add_argument(
        "--csv",
        type=Path,
        help="Optional CSV output path"
    )
    args = parser.parse_args()

    base = read_jar_bundles(BASE_JAR, BASE_PREFIX)
    account = read_jar_bundles(ACCOUNT_JAR, ACCOUNT_PREFIX)
    custom = read_custom_bundles(CUSTOM_DIR)

    if args.locale not in custom:
        parser.error(f"Unknown Europeana locale: {args.locale}")

    coverage_report(base, account, custom)

    # Use English to determine structural key mappings.
    rows = compare_keys(
        base["en"],
        account["en"],
        custom["en"]
    )

    # For other locales, retain the English structural
    # classification but compare localized values.
    if args.locale != "en":
        locale = args.locale

        for row in rows:
            key = row["Legacy key"]
            target = row["Target key"]

            old = custom[locale].get(key)
            base_value = base.get(locale, {}).get(key)
            v3_value = account.get(locale, {}).get(key)

            target_value = account.get(locale, {}).get(
                target,
                base.get(locale, {}).get(target)
            )

            row["Europeana value"] = old
            row["Base value"] = base_value
            row["v3 value"] = v3_value
            row["Target value"] = target_value
            row["Placeholders"] = placeholder_status(
                old, target_value
            )

    comparison_report(rows, args.locale)

    if args.csv:
        write_csv(rows, args.csv)


if __name__ == "__main__":
    main()
