#!/usr/bin/env python3
"""Write UTF-8 TSV test cases for TimeUnitFormatTest.java to stdout."""
from translation_choice import generate_choice_format


def emit(forms, fallback):
    expression = generate_choice_format(forms, fallback=fallback)
    for n, expected in enumerate(forms):
        print(expression, n, expected, sep='\t')
    for n in (len(forms), len(forms) + 1, len(forms) + 100):
        print(expression, n, fallback, sep='\t')


def main():
    emit(['uur'] * 10, 'uur')
    emit(['hours', 'hour'] + ['hours'] * 8, 'hours')
    emit(['minut' if n != 1 else 'minuta' for n in range(2)], 'minuty')
    emit(['minuta' if n == 1 else 'minuty'
          if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14
          else 'minut' for n in range(121)], 'minut')
    emit(['ore', 'oră'] + ['ore'] * 18 + ['de ore'] * 81, 'ore')


if __name__ == '__main__':
    main()
