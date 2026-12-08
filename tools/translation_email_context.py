"""Explicit expiration-context adaptations for active email messages.

Provisional linguistic translations; native-speaker review recommended.
Apply after source selection, before properties serialization.
"""
from translation_common import placeholders

# (locale, key): (expected sentence, replacement sentence)
REPLACEMENTS = {
    ('cs', 'emailVerificationBody'): (
        'Platnost tohoto odkazu vyprší za {3} .',
        'Platnost odkazu je {3}.',
    ),  # legacy
    ('cs', 'emailVerificationBodyHtml'): (
        'Platnost tohoto odkazu vyprší do {3} .',
        'Platnost odkazu je {3}.',
    ),  # legacy
    ('cs', 'passwordResetBody'): (
        'Platnost tohoto odkazu je {3}.',
        'Platnost tohoto odkazu je {3}.',
    ),  # upstream
    ('cs', 'passwordResetBodyHtml'): (
        'Tento odkaz vyprší za {3}.',
        'Platnost odkazu je {3}.',
    ),  # upstream
    ('cs', 'executeActionsBody'): (
        'Platnost tohoto odkazu je {4}.',
        'Platnost tohoto odkazu je {4}.',
    ),  # upstream
    ('cs', 'executeActionsBodyHtml'): (
        'Tento odkaz vyprší za {4}.',
        'Platnost odkazu je {4}.',
    ),  # upstream
    ('et', 'emailVerificationBody'): (
        'See link aegub {3} jooksul .',
        'Lingi kehtivusaeg on {3}.',
    ),  # legacy
    ('et', 'emailVerificationBodyHtml'): (
        'See link aegub {3} jooksul.',
        'Lingi kehtivusaeg on {3}.',
    ),  # legacy
    ('et', 'passwordResetBody'): (
        'See link ja kood aeguvad {3}.',
        'Lingi ja koodi kehtivusaeg on {3}.',
    ),  # legacy
    ('et', 'passwordResetBodyHtml'): (
        'See link aegub {3}.',
        'Lingi kehtivusaeg on {3}.',
    ),  # legacy
    ('et', 'executeActionsBody'): (
        'See link aegub {4} jooksul.',
        'Lingi kehtivusaeg on {4}.',
    ),  # legacy
    ('et', 'executeActionsBodyHtml'): (
        'See link aegub {4} .',
        'Lingi kehtivusaeg on {4}.',
    ),  # legacy
    ('hr', 'emailVerificationBody'): (
        'Ova će veza isteći u roku od {3} .',
        'Rok valjanosti poveznice je {3}.',
    ),  # legacy
    ('hr', 'emailVerificationBodyHtml'): (
        'Ova će veza isteći u roku od {3} .',
        'Rok valjanosti poveznice je {3}.',
    ),  # legacy
    ('hr', 'passwordResetBody'): (
        'Ova poveznica i kod će isteći za {3}.',
        'Rok valjanosti poveznice i koda je {3}.',
    ),  # upstream
    ('hr', 'passwordResetBodyHtml'): (
        'Ova poveznica će isteći za {3}.',
        'Rok valjanosti poveznice je {3}.',
    ),  # upstream
    ('hr', 'executeActionsBody'): (
        'Ova poveznica će isteći za {4}.',
        'Rok valjanosti poveznice je {4}.',
    ),  # upstream
    ('hr', 'executeActionsBodyHtml'): (
        'Ova poveznica će isteći za {4}.',
        'Rok valjanosti poveznice je {4}.',
    ),  # upstream
    ('lt', 'emailVerificationBody'): (
        'Ši nuoroda nustos galioti per {3} .',
        'Nuorodos galiojimo trukmė: {3}.',
    ),  # legacy
    ('lt', 'emailVerificationBodyHtml'): (
        'Ši nuoroda nustos galioti per {3} .',
        'Nuorodos galiojimo trukmė: {3}.',
    ),  # legacy
    ('lt', 'passwordResetBody'): (
        'Ši nuoroda ir kodas galios {3}.',
        'Nuorodos ir kodo galiojimo trukmė: {3}.',
    ),  # legacy
    ('lt', 'passwordResetBodyHtml'): (
        'Ši nuoroda galios {3}.',
        'Nuorodos galiojimo trukmė: {3}.',
    ),  # legacy
    ('lt', 'executeActionsBody'): (
        'Ši nuoroda nustos galioti per {4} .',
        'Nuorodos galiojimo trukmė: {4}.',
    ),  # legacy
    ('lt', 'executeActionsBodyHtml'): (
        'Ši nuoroda nustos galioti per {4} .',
        'Nuorodos galiojimo trukmė: {4}.',
    ),  # legacy
    ('lv', 'emailVerificationBody'): (
        'Šīs saites derīguma termiņš beigsies {3} laikā.',
        'Saites derīguma termiņš ir {3}.',
    ),  # legacy
    ('lv', 'emailVerificationBodyHtml'): (
        'Šīs saites derīguma termiņš beigsies {3} .',
        'Saites derīguma termiņš ir {3}.',
    ),  # legacy
    ('lv', 'passwordResetBody'): (
        'Šīs saites un koda termiņš beigsies pēc {3}.',
        'Saites un koda derīguma termiņš ir {3}.',
    ),  # legacy
    ('lv', 'passwordResetBodyHtml'): (
        'Šīs saites termiņš beigsies pēc {3}.',
        'Saites derīguma termiņš ir {3}.',
    ),  # legacy
    ('lv', 'executeActionsBody'): (
        'Šīs saites derīguma termiņš beigsies {4} .',
        'Saites derīguma termiņš ir {4}.',
    ),  # legacy
    ('lv', 'executeActionsBodyHtml'): (
        'Šīs saites derīguma termiņš beigsies {4} .',
        'Saites derīguma termiņš ir {4}.',
    ),  # legacy
    ('pl', 'emailVerificationBody'): (
        'Ten link wygaśnie w ciągu {3} .',
        'Okres ważności linku to {3}.',
    ),  # legacy
    ('pl', 'emailVerificationBodyHtml'): (
        'Ten link wygaśnie w ciągu {3} .',
        'Okres ważności linku to {3}.',
    ),  # legacy
    ('pl', 'passwordResetBody'): (
        'Odnośnik i kod stracą ważność w ciągu {3}.',
        'Okres ważności linku i kodu to {3}.',
    ),  # upstream
    ('pl', 'passwordResetBodyHtml'): (
        'Ten odnośnik wygaśnie w ciągu {3}.',
        'Okres ważności linku to {3}.',
    ),  # upstream
    ('pl', 'executeActionsBody'): (
        'Odnośnik wygaśnie w ciągu {4}.',
        'Okres ważności linku to {4}.',
    ),  # upstream
    ('pl', 'executeActionsBodyHtml'): (
        'Odnośnik wygaśnie w ciągu {4}.',
        'Okres ważności linku to {4}.',
    ),  # upstream
    ('sk', 'emailVerificationBody'): (
        'Platnosť tohto odkazu vyprší do {3} .',
        'Doba platnosti odkazu je {3}.',
    ),  # legacy
    ('sk', 'emailVerificationBodyHtml'): (
        'Platnosť tohto odkazu vyprší do {3} .',
        'Doba platnosti odkazu je {3}.',
    ),  # legacy
    ('sk', 'passwordResetBody'): (
        'Odkaz a kód sú platné do {3}.',
        'Doba platnosti odkazu a kódu je {3}.',
    ),  # legacy
    ('sk', 'passwordResetBodyHtml'): (
        'Odkaz je platný do {3}.',
        'Doba platnosti odkazu je {3}.',
    ),  # legacy
    ('sk', 'executeActionsBody'): (
        'Tento odkaz vyprší za {4}.',
        'Doba platnosti odkazu je {4}.',
    ),  # upstream
    ('sk', 'executeActionsBodyHtml'): (
        'Platnosť tohto odkazu vyprší za {4}.',
        'Doba platnosti odkazu je {4}.',
    ),  # upstream
    ('sl', 'emailVerificationBody'): (
        'Ta povezava bo potekla čez {3} .',
        'Obdobje veljavnosti povezave: {3}.',
    ),  # legacy
    ('sl', 'emailVerificationBodyHtml'): (
        'Ta povezava bo potekla v {3} .',
        'Obdobje veljavnosti povezave: {3}.',
    ),  # legacy
    ('sl', 'passwordResetBody'): (
        'Ta povezava bo potekla v {3}.',
        'Obdobje veljavnosti povezave: {3}.',
    ),  # upstream
    ('sl', 'passwordResetBodyHtml'): (
        'Ta povezava bo potekla v {3}.',
        'Obdobje veljavnosti povezave: {3}.',
    ),  # upstream
    ('sl', 'executeActionsBody'): (
        'Ta povezava bo potekla v {4}.',
        'Obdobje veljavnosti povezave: {4}.',
    ),  # upstream
    ('sl', 'executeActionsBodyHtml'): (
        'Ta povezava bo potekla v {4}.',
        'Obdobje veljavnosti povezave: {4}.',
    ),  # upstream
}


def adapt_expiration_context(locale, key, value):
    replacement = REPLACEMENTS.get((locale, key))
    if replacement is None:
        return value
    original, revised = replacement
    count = value.count(original)
    if count != 1:
        raise ValueError(
            f'{locale}/{key}: expected one expiration sentence, found {count}'
        )
    result = value.replace(original, revised, 1)
    if placeholders(result) != placeholders(value):
        raise ValueError(f'{locale}/{key}: placeholders changed')
    return result
