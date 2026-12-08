#!/usr/bin/env python3

import argparse
from translation_common import (
    read_jar_bundles,
    read_custom_bundles,
    placeholders,
    serialize_properties,
    convert_messageformat_placeholders,
)
from pathlib import Path

from translation_account import (
    ROOT, BASE_JAR, collect_inventory, classify_keys,
    load_account_bundles, locale_coverage,
)

LOGIN_BASE_PREFIX = "theme/base/login/messages/"
LOGIN_V2_PREFIX = "theme/keycloak.v2/login/messages/"

REUSABLE_LOGIN_KEYS = {
    "accountUpdatedMessage",
    "clients",
    "deleteAccount",
    "email",
    "emailExistsMessage",
    "error-invalid-email",
    "error-non-ascii-local-part-email",
    "europeanaRegistrationUsername",
    "europeanaUsernameHelp",
    "pageNotFound",
    "password-display-name",
    "password-help-text",
    "usernameExistsMessage",
}

REUSABLE_VALIDATION_KEYS = {
    "error-user-attribute-required",
    "error-invalid-length",
    "error-invalid-length-too-short",
    "error-invalid-length-too-long",
    "error-username-invalid-character",
    "error-person-name-invalid-character",
    "error-invalid-value",
}

REUSABLE_ADMIN_KEYS = {
    "add",
    "general",
    "ipAddress",
    "remove",
    "save",
    "signOut",
}

def validation_placeholders_compatible(value, reference):
    actual = placeholders(value)
    expected = placeholders(reference)

    optional = {"{{0}}"}
    required = expected - optional

    return required <= actual <= expected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write approved recovered translations to account bundles",
    )
    args = parser.parse_args()

    try:
        inventory, features = collect_inventory(args.source)
    except ValueError as error:
        parser.error(str(error))

    for feature, keys in sorted(features.items()):
        print(f"\n{feature} ({len(keys)} keys)")
        for key in sorted(keys):
            print(f"  {key}")

    covered = set().union(*features.values())

    print("\n" + "=" * 60)
    print(f"Source files: {len(inventory)}")
    print(f"Unique translation keys: {len(covered)}")

    active_keys, inactive_only = classify_keys(features)

    print(f"Active feature keys: {len(active_keys)}")
    print(f"Inactive-only keys:  {len(inactive_only)}")

    base, v3, custom = load_account_bundles()

    login_base = read_jar_bundles(BASE_JAR, LOGIN_BASE_PREFIX)
    login_v2 = read_jar_bundles(BASE_JAR, LOGIN_V2_PREFIX)
    login_custom = read_custom_bundles(
        ROOT / "theme-v2/login/messages"
    )

    admin_base = read_custom_bundles(
        args.source
        / "js/apps/admin-ui/maven-resources"
        / "theme/keycloak.v2/admin/messages"
    )

    admin_community = read_custom_bundles(
        args.source
        / "js/apps/admin-ui/maven-resources-community"
        / "theme/keycloak.v2/admin/messages"
    )

    admin = {
        locale: {
            **admin_community.get(locale, {}),
            **admin_base.get(locale, {}),
        }
        for locale in admin_base.keys() | admin_community.keys()
    }

    v3_keys = set(v3["en"])
    base_keys = set(base["en"])

    print("\nActive feature key coverage:")
    print(f"Defined in v3:   {len(active_keys & v3_keys)}")
    print(f"Base only:       {len(active_keys & (base_keys - v3_keys))}")

    unresolved = active_keys - v3_keys - base_keys

    print(f"Unresolved:      {len(unresolved)}")

    for key in sorted(unresolved):
        print(f"  {key}")
    print("\nActive feature translation coverage:")
    print(f"{'Locale':<8}{'Native':>8}{'Custom':>8}"
          f"{'Covered':>9}{'Missing':>9}")
    print("-" * 42)

    all_candidates = set()
    all_admin_candidates = set()
    recovered = {}

    account_en = {
        **base["en"],
        **v3["en"],
        **custom["en"],
    }

    login_en = {
        **login_base.get("en", {}),
        **login_v2.get("en", {}),
        **login_custom.get("en", {}),
    }

    for locale in sorted(custom):
        native_keys, custom_keys, covered, missing = locale_coverage(
            active_keys, locale, base, v3, custom
        )
        candidates = set()
        admin_candidates = missing & set(admin.get(locale, {}))
        all_admin_candidates.update(admin_candidates)

        print(
            f"{locale:<8}"
            f"{len(active_keys & native_keys):>8}"
            f"{len(active_keys & custom_keys):>8}"
            f"{len(covered):>9}"
            f"{len(missing):>9}"
        )

        if missing:
            print(f"    Missing: {', '.join(sorted(missing))}")

            login_messages = {
                **login_base.get(locale, {}),
                **login_v2.get(locale, {}),
                **login_custom.get(locale, {}),
            }

            candidates = missing & set(login_messages)
            all_candidates.update(candidates)

            reusable = candidates & REUSABLE_LOGIN_KEYS

            for key in sorted(reusable):
                value = login_messages[key].replace("''", "'")
                reference = account_en.get(key, login_en[key])

                if not value.strip():
                    print(f"    REJECTED {key}: empty value")
                elif placeholders(value) != placeholders(reference):
                    print(f"    REJECTED {key}: placeholder mismatch")
                else:
                    print(f"    APPROVED {key}: {value}")
                    recovered.setdefault(locale, {})[key] = value

            validation_candidates = (
                candidates & REUSABLE_VALIDATION_KEYS
            )

            for key in sorted(validation_candidates):
                reference = account_en.get(key)

                if reference is None:
                    print(f"    REJECTED {key}: no account reference")
                    continue

                try:
                    value = convert_messageformat_placeholders(
                        login_messages[key].replace("''", "'")
                    )
                except ValueError as error:
                    print(f"    REJECTED {key}: {error}")
                    continue

                if not value.strip():
                    print(f"    REJECTED {key}: empty value")
                elif not validation_placeholders_compatible(
                    value, reference
                ):
                    print(f"    REJECTED {key}: placeholder mismatch")
                else:
                    print(f"    APPROVED VALIDATION {key}: {value}")
                    recovered.setdefault(locale, {})[key] = value

            for key in sorted(admin_candidates & REUSABLE_ADMIN_KEYS):
                if key in recovered.get(locale, {}):
                    continue

                value = admin[locale][key]
                reference = account_en.get(key) or admin.get("en", {}).get(key)

                if reference is None:
                    print(f"    REJECTED ADMIN {key}: no English reference")
                elif not value.strip():
                    print(f"    REJECTED ADMIN {key}: empty value")
                elif placeholders(value) != placeholders(reference):
                    print(f"    REJECTED ADMIN {key}: placeholder mismatch")
                else:
                    print(f"    APPROVED ADMIN {key}: {value}")
                    recovered.setdefault(locale, {})[key] = value

        recovered_keys = set(recovered.get(locale, {}))
        remaining = missing - recovered_keys

        print(f"    Login candidates ({len(candidates)}): "
              f"{', '.join(sorted(candidates))}")
        print(f"    Admin candidates ({len(admin_candidates)}): "
              f"{', '.join(sorted(admin_candidates))}")
        print(f"    Approved recoveries ({len(recovered_keys)}): "
              f"{', '.join(sorted(recovered_keys))}")
        print(f"    Remaining ({len(remaining)}): "
              f"{', '.join(sorted(remaining))}")

    print("\nEnglish reference comparison:")
    print("=" * 60)

    for key in sorted(all_candidates):
        print(f"\n{key}")
        print(f"  Account: {account_en.get(key, '[undefined]')}")
        print(f"  Login:   {login_en.get(key, '[undefined]')}")

    print("\nAdmin Console reference comparison:")
    print("=" * 60)

    for key in sorted(all_admin_candidates):
        print(f"\n{key}")
        print(f"  Account: {account_en.get(key, '[undefined]')}")
        print(f"  Admin:   {admin.get('en', {}).get(key, '[undefined]')}")

    print("\nRecovery summary:")
    print("=" * 60)

    for locale, messages in sorted(recovered.items()):
        print(f"  {locale}: {len(messages)} translations")

    total = sum(len(messages) for messages in recovered.values())
    print(f"\nTotal recoverable translations: {total}")

    if args.apply:
        directory = ROOT / "theme-v2/account/messages"

        for locale, messages in sorted(recovered.items()):
            path = directory / f"messages_{locale}.properties"

            additions = serialize_properties(messages)

            with path.open("a", encoding="utf-8") as f:
                f.write("\n")
                f.write(additions.rstrip("\n") + "\n")

            print(f"Updated {path.name}: {len(messages)} translations")
    else:
        print("\nDry run: no files modified.")


if __name__ == "__main__":
    main()
