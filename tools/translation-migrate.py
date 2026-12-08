#!/usr/bin/env python3

import json
from collections import Counter
from pathlib import Path
import argparse

from translation_common import (
    read_jar_bundles,
    read_custom_bundles,
    placeholders,
    parse_properties,
    serialize_properties,
)

ROOT = Path(__file__).resolve().parent.parent

MAPPING_FILE = ROOT / "tools/account-migration.json"
ACCOUNT_JAR = ROOT / "keycloak-account-ui.jar"
ACCOUNT_PREFIX = "theme/keycloak.v3/account/messages/"

ACTIONS = (
    "preserve",
    "prefer_native",
    "transform",
    "review",
    "omit",
)


def validate_mapping(mapping, legacy, reference):
    errors = []
    sources = {}
    targets = {}

    for action in ACTIONS:
        for source, rule in mapping.get(action, {}).items():

            if source in sources:
                errors.append(
                    f"Duplicate source key: {source}"
                )

            sources[source] = action

            if action == "omit":
                continue

            target = (
                rule if isinstance(rule, str)
                else rule["target"]
            )

            if target in targets:
                errors.append(
                    f"Target collision: {target} "
                    f"({targets[target]}, {source})"
                )

            targets[target] = source

            if target not in reference:
                errors.append(
                    f"Unknown v3 target key: {target}"
                )

    for key in sorted(set(legacy) - set(sources)):
        errors.append(f"Unmapped legacy key: {key}")

    for key in sorted(set(sources) - set(legacy)):
        errors.append(f"Unknown legacy key: {key}")

    for key in mapping.get("english_overrides", {}):
        if key not in targets:
            errors.append(f"Unmapped English override: {key}")

    if mapping.get("review"):
        errors.append("Unresolved review entries remain")

    return errors

def migrate_locale(locale, mapping, legacy, native, reference):
    result = {}
    decisions = {}
    issues = []

    for action in ("preserve", "prefer_native", "transform"):
        for source, rule in mapping.get(action, {}).items():

            target = (
                rule if isinstance(rule, str)
                else rule["target"]
            )

            old_value = legacy.get(source)
            native_value = native.get(target)
            value = old_value
            origin = "preserved"

            if action == "prefer_native":
                if (
                    native_value
                    and native_value.strip()
                    and placeholders(native_value)
                    == placeholders(reference[target])
                ):
                    value = native_value
                    origin = "native"

                elif old_value is not None:
                    origin = "legacy_fallback"

                    if isinstance(rule, dict):
                        template = rule.get("fallback_template")

                        if template:
                            fallback = old_value

                            for old, new in rule.get(
                                "fallback_replace", {}
                            ).items():
                                fallback = fallback.replace(old, new)

                            value = template.replace(
                                "{legacy}", fallback
                            )
                            origin = "generated_fallback"

            elif action == "transform":
                if value is not None:
                    for old, new in rule["replace"].items():
                        value = value.replace(old, new)

                    origin = "transformed"

            if locale == "en":
                overrides = mapping.get("english_overrides", {})

                if target in overrides:
                    value = overrides[target]
                    origin = "english_override"

            if value is None or not value.strip():
                issues.append(
                    (target, "Missing translation")
                )
                continue

            expected = placeholders(reference[target])
            actual = placeholders(value)

            if actual != expected:
                issues.append(
                    (
                        target,
                        f"Placeholder mismatch: "
                        f"expected {sorted(expected)}, "
                        f"found {sorted(actual)}"
                    )
                )
                continue

            decisions[target] = origin

            if origin == "generated_fallback":
                issues.append(
                    (target, "Generated fallback needs linguistic review")
                )

            # Native translations are inherited,
            # not duplicated in the custom theme.
            if origin != "native":
                result[target] = value

    return result, decisions, issues

def validate_roundtrip(locale, properties):
    serialized = serialize_properties(properties)
    restored = parse_properties(serialized)

    if restored != properties:
        differing_keys = sorted(
            key
            for key in properties.keys() | restored.keys()
            if properties.get(key) != restored.get(key)
        )

        raise ValueError(
            f"Serialization failed for locale {locale}: "
            f"{', '.join(differing_keys)}"
        )

def main():
    parser = argparse.ArgumentParser(
        description="Migrate Account Console translations"
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write the migrated message bundles",
    )
    args = parser.parse_args()

    mapping = json.loads(
        MAPPING_FILE.read_text(encoding="utf-8")
    )

    custom = read_custom_bundles(
        ROOT / mapping["sourceTheme"] / "messages"
    )

    account = read_jar_bundles(
        ACCOUNT_JAR, ACCOUNT_PREFIX
    )

    errors = validate_mapping(
        mapping, custom["en"], account["en"]
    )

    print("Account Console migration")
    print("=" * 60)

    for action in ACTIONS:
        count = len(mapping.get(action, {}))
        print(f"{action:<20}{count:>5}")

    print("-" * 60)
    print(f"Legacy keys:         {len(custom['en'])}")
    print(f"Supported locales:   {len(custom)}")
    print(f"v3 reference keys:   {len(account['en'])}")

    if errors:
        print("\nMapping validation FAILED")
        for error in errors:
            print(f"  - {error}")
        raise SystemExit(1)

    print("\nMapping validation PASSED")

    totals = Counter()

    print("\nMigration dry run")
    print("=" * 76)

    print(
        f"{'Locale':<8}"
        f"{'Preserved':>11}"
        f"{'Native':>8}"
        f"{'Transform':>11}"
        f"{'Fallback':>10}"
        f"{'Override':>10}"
        f"{'Issues':>8}"
    )

    print("-" * 76)

    all_issues = []
    migrated_bundles = {}

    for locale in sorted(custom):
        result, decisions, issues = migrate_locale(
            locale,
            mapping,
            custom[locale],
            account.get(locale, {}),
            account["en"],
        )

        validate_roundtrip(locale, result)
        migrated_bundles[locale] = result

        counts = Counter(decisions.values())
        totals.update(counts)

        fallbacks = (
            counts["legacy_fallback"]
            + counts["generated_fallback"]
        )

        print(
            f"{locale:<8}"
            f"{counts['preserved']:>11}"
            f"{counts['native']:>8}"
            f"{counts['transformed']:>11}"
            f"{fallbacks:>10}"
            f"{counts['english_override']:>10}"
            f"{len(issues):>8}"
        )

        for key, message in issues:
            all_issues.append((locale, key, message))

    print("-" * 76)

    print("\nMigration totals")

    for origin, count in sorted(totals.items()):
        print(f"{origin:<25}{count:>6}")

    print(f"\nIssues: {len(all_issues)}")

    for locale, key, message in all_issues:
        print(f"  [{locale}] {key}: {message}")

    print(f"\nSerialization validated for {len(custom)} locales.")

    if not args.apply:
        print("No files written.")
        return

    expected = len(custom) * sum(
        len(mapping.get(action, {}))
        for action in ("preserve", "prefer_native", "transform")
    )

    if sum(totals.values()) != expected:
        raise SystemExit(
            "Migration incomplete. No files written."
        )

    target_dir = ROOT / mapping["targetTheme"] / "messages"

    if target_dir.exists():
        raise SystemExit(
            f"Target directory already exists: {target_dir}\n"
            "No files overwritten."
        )

    target_dir.mkdir(parents=True)

    for locale, properties in sorted(migrated_bundles.items()):
        path = target_dir / f"messages_{locale}.properties"

        path.write_text(
            serialize_properties(properties),
            encoding="utf-8",
        )

    print(f"\nWritten {len(migrated_bundles)} message bundles.")
    print(f"Target: {target_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()