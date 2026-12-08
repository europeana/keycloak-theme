"""Shared email bundle inventory and selection rules."""
from pathlib import Path
from translation_common import read_custom_bundles, parse_properties, placeholders

ROOT = Path(__file__).resolve().parent.parent
UNIT = 'linkExpirationFormatter.timePeriodUnit.'
CUSTOM = {'emailVerificationBody', 'emailVerificationBodyHtml'}

UNITS = {UNIT + unit for unit in ('seconds', 'minutes', 'hours', 'days')}
ACTIVE = CUSTOM | UNITS | {
    'emailVerificationSubject',
    'passwordResetSubject', 'passwordResetBody', 'passwordResetBodyHtml',
    'executeActionsSubject', 'executeActionsBody', 'executeActionsBodyHtml',
    'requiredAction.UPDATE_PASSWORD', 'requiredAction.UPDATE_PROFILE',
    'requiredAction.VERIFY_EMAIL',
    'emailTestSubject', 'emailTestBody', 'emailTestBodyHtml',
}
OBSOLETE = {key + '.1' for key in UNITS} | {'requiredAction.terms_and_conditions'}


def active_status(key, a, b, reference, old_en):
    if key in CUSTOM:
        if not a:
            return 'Missing custom translation'
        if placeholders(a) != placeholders(old_en[key]):
            return 'Custom placeholder review'
        return 'Custom translation available'
    if key in UNITS:
        if b:
            return 'Upstream time unit available'
        return 'Time unit conversion review' if a else 'Missing translation'
    expected = placeholders(reference[key])
    if b and placeholders(b) == expected:
        return 'Upstream translation available'
    if a and placeholders(a) == expected:
        return 'Legacy recovery review'
    if a or b:
        return 'Placeholder review'
    return 'Missing translation'


def load(directory):
    if not directory.is_dir():
        raise SystemExit(f'Missing bundle directory: {directory}')
    return read_custom_bundles(directory)


def load_email_sources(source):
    legacy_dir = ROOT / 'theme/email'
    legacy = load(legacy_dir / 'messages')
    config = parse_properties((legacy_dir / 'theme.properties').read_text(encoding='utf-8-sig'))
    locales = sorted(set(config['locales'].split(',')))
    base = load(source / 'themes/src/main/resources/theme/base/email/messages')
    community = load(source / 'themes/src/main/resources-community/theme/base/email/messages')
    upstream = {locale: {**community.get(locale, {}), **base.get(locale, {})}
                for locale in base.keys() | community.keys()}
    if not upstream.get('en') or not legacy.get('en'):
        raise SystemExit('Missing English reference bundle')
    reference = upstream['en']
    old_en = legacy['en']
    keys = set(reference) | CUSTOM
    if ACTIVE - set(reference) or CUSTOM - set(old_en):
        raise SystemExit('Active keys missing from English references: ' +
                         ', '.join(sorted((ACTIVE - set(reference)) | (CUSTOM - set(old_en)))))
    return locales, legacy, upstream, reference, old_en
