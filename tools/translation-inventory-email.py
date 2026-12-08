#!/usr/bin/env python3
"""Read-only inventory of legacy and upstream email message bundles."""
import argparse
from pathlib import Path
from collections import Counter
from translation_common import placeholders
from translation_email import (
    UNIT, CUSTOM, ACTIVE, OBSOLETE, active_status, load_email_sources,
)


def review_recovery(focused, legacy, upstream, reference, old_en):
    entries = focused.get('Legacy recovery review', [])
    by_key = {}
    for locale, key in entries:
        by_key.setdefault(key, []).append(locale)
    print(f'Legacy recovery candidates: {len(entries)}')
    for key, locales in sorted(by_key.items()):
        print(f'\n{key} ({len(locales)}):')
        print(f'  Legacy English:   {old_en.get(key)!r}')
        print(f'  Upstream English: {reference[key]!r}')
        print(f'  Expected placeholders: {sorted(placeholders(reference[key]))}')
        for locale in sorted(locales):
            value = legacy[locale][key]
            current = upstream.get(locale, {}).get(key)
            print(f'  {locale}:')
            print(f'    Legacy:   {value!r}')
            print(f'    Upstream: {current!r}')
            print(f'    Legacy placeholders: {sorted(placeholders(value))}')
            if current and current.strip():
                print(f'    Upstream placeholders: {sorted(placeholders(current))}')
                print('    Reason: upstream placeholder mismatch')
            else:
                print('    Reason: upstream translation absent or blank')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Keycloak source checkout')
    parser.add_argument('--review-recovery', action='store_true',
                        help='Print only the active legacy recovery comparison')
    args = parser.parse_args()
    locales, legacy, upstream, reference, old_en = load_email_sources(args.source)
    keys = set(reference) | CUSTOM
    focused = {}
    if args.review_recovery:
        for locale in locales:
            for key in sorted(ACTIVE):
                a = legacy.get(locale, {}).get(key)
                b = upstream.get(locale, {}).get(key)
                a = a if a and a.strip() else None
                b = b if b and b.strip() else None
                status = active_status(key, a, b, reference, old_en)
                focused.setdefault(status, []).append((locale, key))
        review_recovery(focused, legacy, upstream, reference, old_en)
        return
    print(f'Supported locales: {len(locales)}')
    print(f'Upstream English keys: {len(reference)}')
    print(f'Legacy English keys: {len(old_en)}')
    print('\nEnglish reference comparison:')
    for key in sorted(set(reference) | set(old_en)):
        old, new = old_en.get(key), reference.get(key)
        if old != new:
            print(f'  {key}\n    Legacy:   {old!r}\n    Upstream: {new!r}')
    totals = Counter()
    for locale in locales:
        old = legacy.get(locale, {})
        new = upstream.get(locale, {})
        groups = {}
        def record(category, key):
            groups.setdefault(category, []).append(key)
            totals[category] += 1
        for key in sorted(keys | set(old)):
            a, b = old.get(key), new.get(key)
            a = a if a and a.strip() else None
            b = b if b and b.strip() else None
            if key in ACTIVE:
                status = active_status(key, a, b, reference, old_en)
                focused.setdefault(status, []).append((locale, key))
            if key in OBSOLETE and key not in keys:
                category = 'Obsolete legacy key'
            elif key not in keys:
                category = 'Legacy-only key (review)'
            elif key in CUSTOM:
                category = 'Custom override (review)' if a else 'Missing custom translation'
            elif key.startswith(UNIT):
                if b:
                    category = 'Time unit: upstream available'
                elif a:
                    category = 'Time unit: legacy conversion review'
                else:
                    category = 'Time unit: missing'
            elif a and b:
                category = 'Identical override' if a == b else 'Differing override (review)'
            elif b:
                category = 'Upstream only'
            elif a:
                category = 'Legacy recovery candidate (review)'
            else:
                category = 'Missing in both sources'
            record(category, key)
            if not key.startswith(UNIT):
                for label, value, expected in [
                    ('Legacy', a, old_en.get(key) if key in CUSTOM else reference.get(key)),
                    ('Upstream', b, reference.get(key)),
                ]:
                    if expected and value and placeholders(value) != placeholders(expected):
                        record(f'{label} placeholder mismatch (review)', key)
        print(f'\n{locale}:')
        for category, items in sorted(groups.items()):
            print(f'  {category} ({len(items)}): {", ".join(items)}')
        print('  Time unit values:')
        for unit in ('seconds', 'minutes', 'hours', 'days'):
            key = UNIT + unit
            print(f'    {unit}: legacy={old.get(key)!r}; singular={old.get(key + ".1")!r}; upstream={new.get(key)!r}')
    print('\nSummary (placeholder warnings overlap other categories):')
    for category, count in sorted(totals.items()):
        print(f'  {category}: {count}')

    print('\nActive email translation coverage:')
    print(f'  Active keys: {len(ACTIVE)}')
    print(f'  Inactive upstream keys: {len(set(reference) - ACTIVE)}')
    print(f'  Expected entries: {len(ACTIVE) * len(locales)}')
    for status, entries in sorted(focused.items()):
        print(f'  {status}: {len(entries)}')
    print(f'  Classified entries: {sum(map(len, focused.values()))}')
    print('\nActive translation worklist (grouped by key):')
    for status, entries in sorted(focused.items()):
        if status.endswith('available'):
            continue
        print(f'  {status}:')
        by_key = {}
        for locale, key in entries:
            by_key.setdefault(key, []).append(locale)
        for key, missing_locales in sorted(by_key.items()):
            print(f'    {key}: {", ".join(missing_locales)}')


if __name__ == '__main__':
    main()
