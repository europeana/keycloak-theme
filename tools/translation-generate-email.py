#!/usr/bin/env python3
"""Generate active email overrides; dry-run unless --output is supplied."""
import argparse
from collections import Counter
from pathlib import Path

from translation_common import parse_properties, serialize_properties, placeholders
from translation_email import ACTIVE, CUSTOM, UNITS, UNIT, active_status, load_email_sources
from translation_email_context import REPLACEMENTS, adapt_expiration_context
from translation_time_units import LOCALES, LIMITS, generate_unit_expression


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--output', type=Path, help='New directory for generated bundles; must not exist')
    args = parser.parse_args()
    locales, legacy, upstream, reference, old_en = load_email_sources(args.source)
    if set(locales) != set(LOCALES):
        raise ValueError('Locale inventory differs from time-unit generator')
    counts = Counter()
    overrides = Counter()
    adapted = set()
    rendered = {}
    for locale in locales:
        bundle = {}
        for key in sorted(ACTIVE):
            if key in UNITS:
                unit = key.removeprefix(UNIT).removesuffix('s')
                value, _, _ = generate_unit_expression(locale, unit)
                origin = 'generated'
                include = True
            else:
                a = legacy.get(locale, {}).get(key)
                b = upstream.get(locale, {}).get(key)
                a = a if a and a.strip() else None
                b = b if b and b.strip() else None
                status = active_status(key, a, b, reference, old_en)
                if status == 'Custom translation available':
                    value, origin = a, 'custom'
                elif status == 'Legacy recovery review':
                    value, origin = a, 'recovered'
                elif status == 'Upstream translation available':
                    value, origin = b, 'upstream'
                else:
                    raise ValueError(f'{locale}/{key}: {status}')
                original = value
                value = adapt_expiration_context(locale, key, value)
                if (locale, key) in REPLACEMENTS:
                    adapted.add((locale, key))
                    counts['context changed' if value != original else 'context unchanged'] += 1
                if key.endswith('Body'):
                    normalized = value.replace('\\n', '\n')
                    if normalized != value:
                        counts['newline normalized'] += 1
                    value = normalized
                expected = old_en[key] if key in CUSTOM else reference[key]
                if placeholders(value) != placeholders(expected):
                    raise ValueError(f'{locale}/{key}: placeholder mismatch')
                include = origin != 'upstream' or value != original
            counts[origin] += 1
            if include:
                bundle[key] = value
                overrides[origin] += 1
                print(f'{locale}/{key}: {origin} -> {value!r}')
        text = serialize_properties(bundle)
        if parse_properties(text) != bundle:
            raise ValueError(f'{locale}: properties round-trip mismatch')
        rendered[locale] = text
    if adapted != set(REPLACEMENTS):
        raise ValueError('Not all context replacements were checked')
    expected_counts = {'custom': 50, 'recovered': 77, 'upstream': 248, 'generated': 100,
                       'context changed': 46, 'context unchanged': 2}
    for name, expected in expected_counts.items():
        if counts[name] != expected:
            raise ValueError(f'{name}: expected {expected}, got {counts[name]}')
    print('\nCoverage:')
    for name, count in sorted(counts.items()):
        print(f'  {name}: {count}')
    print(f'  Active entries: {sum(counts[k] for k in ("custom", "recovered", "upstream", "generated"))}')
    print('\nOverrides:')
    for name, count in sorted(overrides.items()):
        print(f'  {name}: {count}')
    print(f'  Total: {sum(overrides.values())}')
    print(f'  Bundles validated: {len(rendered)}')
    if args.output is None:
        print('Dry-run: no files written.')
    else:
        args.output.mkdir(parents=True, exist_ok=False)
        for locale, text in rendered.items():
            (args.output / f'messages_{locale}.properties').write_text(text, encoding='utf-8')
        print(f'Written to {args.output}')


if __name__ == '__main__':
    main()
