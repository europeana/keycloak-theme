#!/usr/bin/env python3
"""Read-only comparison of generated and upstream email time-unit forms."""
import argparse
import subprocess
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from translation_common import read_custom_bundles
from translation_time_units import LOCALES, LIMITS, generate_unit_expression

PREFIX = 'linkExpirationFormatter.timePeriodUnit.'
TOOLS = Path(__file__).resolve().parent


def load_upstream(source):
    directories = [
        source / 'themes/src/main/resources-community/theme/base/email/messages',
        source / 'themes/src/main/resources/theme/base/email/messages',
    ]
    bundles = defaultdict(dict)
    for directory in directories:
        if not directory.is_dir():
            raise FileNotFoundError(directory)
        for locale, messages in read_custom_bundles(directory).items():
            bundles[locale].update(messages)
    return bundles


def tsv_row(*fields):
    fields = [str(field) for field in fields]
    if any(any(c in field for c in '\t\r\n') for field in fields):
        raise ValueError(f'Unsupported TSV field: {fields!r}')
    return '\t'.join(fields) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Keycloak source checkout')
    args = parser.parse_args()
    upstream = load_upstream(args.source)
    entries = {}
    results = defaultdict(list)
    expected = set()

    with tempfile.TemporaryDirectory(prefix='time-unit-compare-') as tmp:
        fixture = Path(tmp) / 'comparison.tsv'
        with fixture.open('w', encoding='utf-8') as out:
            for locale in LOCALES:
                for unit, limit in LIMITS.items():
                    key = PREFIX + unit + 's'
                    old = upstream[locale].get(key)
                    new, forms, fallback = generate_unit_expression(locale, unit)
                    entries[locale, unit] = (old, new, limit)
                    if old is None or not old.strip():
                        continue
                    for n in range(limit + 1):
                        out.write(tsv_row(locale, unit, n, old, new))
                        expected.add((locale, unit, n))

        if expected:
            completed = subprocess.run(
                ['java', str(TOOLS / 'TimeUnitFormatCompare.java'), str(fixture)],
                check=True, capture_output=True, encoding='utf-8',
            )
            for line in completed.stdout.splitlines():
                locale, unit, quantity, status, old_form, new_form = line.split('\t')
                n = int(quantity)
                if status not in {'EQUIVALENT', 'CHANGED', 'ERROR'}:
                    raise ValueError(f'Unexpected Java status: {status}')
                expected.remove((locale, unit, n))
                results[locale, unit].append((n, status, old_form, new_form))
            if expected:
                raise RuntimeError(f'Missing {len(expected)} Java comparison results')

    counts = Counter()
    quantities = Counter()
    for (locale, unit), (old, new, limit) in entries.items():
        rows = results[locale, unit]
        errors = [row for row in rows if row[1] == 'ERROR']
        changes = [row for row in rows if row[1] == 'CHANGED']
        quantities.update(row[1] for row in rows)
        if old is None or not old.strip():
            status = 'NEW'
        elif errors:
            status = 'ERROR'
        elif changes:
            status = 'CHANGED'
        else:
            status = 'EQUIVALENT'
        counts[status] += 1
        print(f'\n{locale}/{unit}: {status} (0..{limit})')
        print(f'  Upstream:  {old!r}')
        print(f'  Generated: {new!r}')
        if changes:
            print(f'  Differing quantities: {len(changes)}/{len(rows)}')
            # Show distinct form pairs, including the first quantity for each.
            seen = set()
            for n, _, before, after in changes:
                pair = (before, after)
                if pair in seen:
                    continue
                seen.add(pair)
                if len(seen) <= 8:
                    print(f'    {n}: {before!r} -> {after!r}')
            if len(seen) > 8:
                print(f'    ... {len(seen) - 8} further distinct form pairs')
        if errors:
            print(f'  Formatting errors: {len(errors)}')
            for n, _, message, _ in errors[:3]:
                print(f'    {n}: {message}')

    print('\nEntry summary:')
    for status in ('EQUIVALENT', 'CHANGED', 'NEW', 'ERROR'):
        print(f'  {status}: {counts[status]}')
    print(f'  Total: {sum(counts.values())}')
    print('\nQuantity comparison summary (existing upstream entries only):')
    for status in ('EQUIVALENT', 'CHANGED', 'ERROR'):
        print(f'  {status}: {quantities[status]}')
    print(f'  Total: {sum(quantities.values())}')
    if counts['ERROR']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
