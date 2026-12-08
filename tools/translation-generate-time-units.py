#!/usr/bin/env python3
"""Generate email time-unit expressions or Java TSV test fixtures."""

import argparse

from translation_time_units import (
    LOCALES,
    LOCALE_MAP,
    LIMITS,
    generate_unit_expression,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture', action='store_true', help='Emit Java test TSV instead of review')
    args = parser.parse_args()
    count = 0

    for locale in LOCALES:
        if not args.fixture:
            print(f'\n{locale}:')

        for unit, limit in LIMITS.items():
            expression, forms, fallback = generate_unit_expression(
                locale, unit
            )
            count += len(forms)

            if args.fixture:
                for n, form in enumerate(forms):
                    print(expression, n, form, sep='\t')
                for n in (limit + 1, limit + 100):
                    print(expression, n, fallback, sep='\t')
            else:
                if locale == 'ga':
                    source = 'Irish grammatical rules'
                elif locale == 'mt':
                    source = 'CLDR (abbreviated)'
                else:
                    source = f'CLDR ({LOCALE_MAP.get(locale, locale)})'

                print(f'  {unit} (0..{limit}; {source}; fallback={fallback}):')
                print(f'    linkExpirationFormatter.timePeriodUnit.{unit}s={expression}')

    if not args.fixture:
        print(f'\n{count} in-range forms; {len(LOCALES)*len(LIMITS)} generated entries')


if __name__ == '__main__':
    main()
