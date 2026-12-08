"""Shared locale rules and generation of email time-unit expressions."""
import re
from babel.units import format_unit
from translation_choice import generate_choice_format

LOCALES = 'bg cs da de el en es et eu fi fr ga hr hu it lt lv mt nl pl pt ro sk sl sv'.split()
LOCALE_MAP = {'pt': 'pt_PT'}
LIMITS = {'second': 59, 'minute': 120, 'hour': 48, 'day': 365}

def resolve_irish_unit_form(unit, n):
    if unit == 'second':
        if 2 <= n <= 6 or 12 <= n <= 16:
            return 'shoicind'
        return 'soicind'

    if unit == 'hour':
        if 7 <= n <= 10 or 17 <= n <= 19:
            return 'n-uair an chloig'
        return 'uair an chloig'

    if unit == 'minute':
        return 'nóiméad'

    if unit == 'day':
        return 'lá'

    raise ValueError(f'Unsupported Irish time unit: {unit}')

def resolve_unit_form(locale, unit, n):
    if locale == 'ga':
        return resolve_irish_unit_form(unit, n)

    babel_locale = LOCALE_MAP.get(locale, locale)
    value = format_unit(
        n, f'duration-{unit}',
        length='short' if locale == 'mt' else 'long',
        locale=babel_locale,
        format='0'
    )

    match = re.fullmatch(
        re.escape(str(n)) + r'\s+([^\s].*)', value
    )

    if not match:
        raise ValueError(
            f'{locale}/{unit}/{n}: incompatible pattern {value!r}'
        )

    form = match.group(1)

    if form == f'duration-{unit}':
        raise ValueError(
            f'{locale}/{unit}: missing unit translation'
        )

    return form

def generate_unit_expression(locale, unit):
    limit = LIMITS[unit]

    forms = [
        resolve_unit_form(locale, unit, n)
        for n in range(limit + 1)
    ]

    # Explicit approximation outside the supported range.
    fallback = resolve_unit_form(locale, unit, 1000)
    expression = generate_choice_format(forms, fallback=fallback)

    return expression, forms, fallback