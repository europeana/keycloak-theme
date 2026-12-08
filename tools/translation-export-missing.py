#!/usr/bin/env python3
"""Export missing Account Console translations as a JSON worklist."""
import argparse
import json
from pathlib import Path

from translation_account import (
    ACTIVE_FEATURES,
    collect_inventory,
    classify_keys,
    load_account_bundles,
    locale_coverage,
)
from translation_common import placeholders


def build_worklist(source):
    _, features = collect_inventory(source)
    active_keys, _ = classify_keys(features)
    base, v3, custom = load_account_bundles()
    english = {**base['en'], **v3['en'], **custom['en']}
    locales = sorted(custom)
    missing_by_key = {}

    for locale in locales:
        _, _, _, missing = locale_coverage(
            active_keys, locale, base, v3, custom
        )
        for key in missing:
            missing_by_key.setdefault(key, []).append(locale)

    entries = []
    for key, missing_locales in sorted(missing_by_key.items()):
        reference = english.get(key)
        if reference is None or not reference.strip():
            raise ValueError(f'No usable English reference for {key}')
        entries.append({
            'key': key,
            'english': reference,
            'features': sorted(
                feature for feature, keys in features.items()
                if feature in ACTIVE_FEATURES and key in keys
            ),
            'placeholders': sorted(placeholders(reference)),
            'missing_locales': missing_locales,
        })

    return {
        'theme': 'account',
        'active_keys': len(active_keys),
        'locales': locales,
        'missing_keys': len(entries),
        'missing_translations': sum(
            len(entry['missing_locales']) for entry in entries
        ),
        'entries': entries,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    try:
        worklist = build_worklist(args.source)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(worklist, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
