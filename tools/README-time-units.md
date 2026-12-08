# Email time-unit translation generator

## Purpose

This tooling was developed as part of EA-4682, the migration of the Europeana Keycloak theme from Keycloak 23.0.7 to 26.8.1.

The email theme formats the remaining lifetime of action links in seconds, minutes, hours or days. Legacy translations supplied separate singular (`.1`) and plural properties. The current Keycloak formatter no longer selects the `.1` properties. This was observed at runtime as the English text `1 hours`.

Rather than simply restore singular/plural distinctions, the generator uses locale-specific numerical forms to improve the grammatical quality of all 25 supported languages.

## Keycloak formatting contract

The upstream implementation is `services/src/main/java/org/keycloak/theme/beans/LinkExpirationFormatterMethod.java` in the Keycloak source tree.

The formatter converts the supplied lifetime in minutes to seconds and selects the largest unit that represents the duration exactly as an integer. It obtains the corresponding message property and formats it using Java `MessageFormat`, passing the numerical quantity as argument zero. It then prefixes the result with the quantity and a space:

```java
return value + " " + MessageFormat.format(
    messages.getProperty("linkExpirationFormatter.timePeriodUnit." + unitKey),
    value
);
```

The four message keys are:

```properties
linkExpirationFormatter.timePeriodUnit.seconds
linkExpirationFormatter.timePeriodUnit.minutes
linkExpirationFormatter.timePeriodUnit.hours
linkExpirationFormatter.timePeriodUnit.days
```

For example, an English hour expression can be represented as:

```properties
linkExpirationFormatter.timePeriodUnit.hours={0,choice,0#hours|1#hour|2#hours}
```

Invariant units need only a literal value. Dutch `uur`, for example, is appropriate after both 1 and 12.

### Why generate ChoiceFormat expressions?

Java ChoiceFormat selects values using numerical intervals. It cannot directly express recurring modulo-based grammatical rules, such as the Polish distinction between 22 and 12 minutes or the Slovenian distinction between 102 and 105 hours.

The generator evaluates the desired form at each integer within a bounded range and emits a new ChoiceFormat boundary whenever the form changes. This permits recurring grammatical patterns to be represented using the existing Keycloak formatter, without introducing a custom Java provider.

## Tooling

| File | Responsibility |
| --- | --- |
| `translation-generate-time-units.py` | Resolve locale-specific forms, generate expressions and emit review output or Java test fixtures. |
| `translation_choice.py` | Compile a sequence of forms into a ChoiceFormat expression, with an explicit fallback. |
| `test_translation_choice.py` | Unit tests for the compiler. |
| `TimeUnitFormatTest.java` | Evaluate generated expressions using Java MessageFormat and compare with expected forms. |
| `translation-test-choice-java.py` | Generate fixtures for testing the ChoiceFormat compiler independently. |

The generator is read-only with respect to the theme: its output is written to standard output. Generation alone does not modify or install message bundles.

## Translation methodology

The default source is Unicode CLDR unit-formatting data, accessed through Babel 2.19.0. For each locale, unit and integer quantity, the generator requests a long duration format with an ungrouped numerical prefix. It extracts the unit text after the number, rejecting incompatible output patterns and missing-unit identifiers.

The extracted forms are compiled into Java ChoiceFormat expressions. Where the form is invariant, the compiler emits a literal instead.

This approach uses actual CLDR unit patterns rather than assuming that a language's plural categories alone determine the correct noun form.

### Locale coverage

The supported locales are:

`bg, cs, da, de, el, en, es, et, eu, fi, fr, ga, hr, hu, it, lt, lv, mt, nl, pl, pt, ro, sk, sl, sv`.

### Locale-specific decisions

#### Portuguese (`pt`)

The theme's `pt` locale is resolved through Babel as `pt_PT`, explicitly selecting European Portuguese rather than Babel's default Portuguese conventions. This affects, among other things, the form used with zero.

#### Estonian (`et`) and Swedish (`sv`)

The CLDR long day units are retained rather than overridden with the legacy vocabulary: Estonian `ööpäev` (with the appropriate inflected form) and Swedish `dygn`. These express a 24-hour duration more specifically than a general calendar day. This is a deliberate terminology change, not a requirement of the compiler.

#### Maltese (`mt`)

The generator requests CLDR short unit patterns instead of long patterns:

| Unit | Form |
| --- | --- |
| Second | `s` |
| Minute | `min` |
| Hour | `h` |
| Day | `d` |

Maltese full numeral constructions can require a suffix attached directly to the numeral, for example `15-il minuta`. Keycloak's compulsory space between the numerical value and the unit prevents a message property from expressing that construction correctly. Abbreviated units avoid this structural limitation without requiring a custom formatter.

The resulting notation is intentionally less prose-like than the long forms used for most other locales. Its suitability in complete Maltese email sentences remains subject to native-speaker review.

#### Irish (`ga`)

Babel's available duration patterns do not provide satisfactory fully spelled-out forms for all four units. The generator therefore uses a dedicated resolver, `resolve_irish_unit_form()`.

The current implementation is a provisional interpretation of Irish numeral mutation rules and simplified conventions for written digits. It is not a general-purpose Irish inflection engine.

| Quantity | Seconds | Minutes | Hours | Days |
| --- | --- | --- | --- | --- |
| 0–1 | soicind | nóiméad | uair an chloig | lá |
| 2–6 | shoicind | nóiméad | uair an chloig | lá |
| 7–10 | soicind | nóiméad | n-uair an chloig | lá |
| 11 | soicind | nóiméad | uair an chloig | lá |
| 12–16 | shoicind | nóiméad | uair an chloig | lá |
| 17–19 | soicind | nóiméad | n-uair an chloig | lá |
| 20 onwards | soicind | nóiméad | uair an chloig | lá |

The hour expression `uair an chloig` distinguishes elapsed time from counting occurrences and is already present in the legacy Europeana verification email (`24 uair an chloig`). All three active Irish email types use the construction `laistigh de` (within) before the formatted duration.

The rules were developed with reference to the Irish grammatical standard and An Gúm's house style, particularly its guidance on numeral mutations. The exact ranges, including the treatment of teens, zero and the contextual effects of `laistigh de`, have not been independently validated by a native speaker. The references below are research starting points, not certification of every table entry.

The Irish resolver supplies forms to the same compiler as the CLDR-derived locales; no ChoiceFormat expressions are manually maintained.

## Numerical coverage and fallback

The generator evaluates inclusive integer ranges:

| Unit | Supported range | Forms per locale |
| --- | --- | ---: |
| Seconds | 0–59 | 60 |
| Minutes | 0–120 | 121 |
| Hours | 0–48 | 49 |
| Days | 0–365 | 366 |
| Total | | 596 |

Across 25 locales this yields 14,900 in-range forms and 100 message entries.

These are engineering coverage bounds, not restrictions on Keycloak configuration. They comfortably cover the production action-token lifetimes observed during migration (1 hour for user-initiated actions and 12 hours by default for admin-initiated actions). Explicit action lifetimes and future configuration changes may exceed them.

For quantities above a unit's supported range, the compiler uses a fixed fallback form obtained by resolving that unit at quantity 1000. This is an explicit approximation: it does not guarantee grammatical correctness for arbitrary larger quantities. Negative and fractional durations are outside the intended domain.

Although the seconds unit is generated and tested, the inspected Keycloak implementation accepts a lifetime in minutes, so positive integral minute inputs normally do not exercise seconds at runtime.

## Dependencies and setup

Run the following commands from the repository root. A project-local virtual environment avoids modifying the system Python installation.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install Babel==2.19.0
```

The development environment used Python 3.14 and Java 17 (Temurin 17.0.18). A Java installation supporting source-file execution is required for the verification commands below.

Keep `.venv/` out of version control. The Babel version should be pinned in `tools/requirements.txt` if that dependency file is maintained; in that case installation can use `python -m pip install -r tools/requirements.txt`.

## Regeneration and review

Generate a human-readable report:

```sh
python tools/translation-generate-time-units.py \
    > /tmp/email-time-units-generated.txt
```

The report groups entries by locale and identifies the numerical range, source attribution and fallback form. The source labels distinguish CLDR locale mappings, abbreviated Maltese forms and the Irish grammatical resolver.

Expected final summary:

```text
14900 in-range forms; 100 generated entries
```

Review changes against the existing theme and upstream Keycloak before applying the generated properties. When updating Babel or the numerical ranges, regenerate and review the differences rather than assuming that new CLDR data is identical to the previous version.

## Verification

Run the compiler unit tests:

```sh
python -m unittest discover -s tools -p 'test_translation_choice.py' -v
```

Generate the full Java test fixture and execute it:

```sh
python tools/translation-generate-time-units.py \
    --fixture > /tmp/time-unit-test.tsv

java tools/TimeUnitFormatTest.java /tmp/time-unit-test.tsv
```

The fixture contains the generated expression, numerical argument and expected unit form, separated by tabs. Every supported integer is tested, together with two out-of-range quantities per entry (`limit + 1` and `limit + 100`).

### Recorded verification result (2 December 2026)

```text
15100 cases, 15100 passed, 0 failed
```

This comprises 14,900 in-range cases and 200 fallback cases. The full suite passed again after removal of the temporary locale-deferral mechanism and correction of source attribution.

These tests verify that Java MessageFormat reproduces the forms supplied by the generator. Because the expected forms are derived from the same resolver, they do not independently verify the linguistic rules or the quality of CLDR translations. They also do not test property-file serialization, resource loading, email rendering or actual Keycloak action-token lifetimes.

## Integration and remaining checks

At the time of this documentation, the generator has been implemented and tested, but the generated entries have not yet been integrated into the new email theme.

Before considering the migration complete:

- Compare all 100 generated entries with upstream Keycloak and the legacy Europeana bundles.
- Integrate the selected entries using the repository's properties serialization conventions; verify that non-ASCII text and MessageFormat syntax survive loading.
- Remove obsolete `.1` keys from the migrated bundles where appropriate.
- Verify complete HTML and plain-text emails at runtime, including singular and plural durations and representative locale-specific cases.
- Seek native-speaker review of the Irish rules and Maltese abbreviations; review other changed terminology where practical.
- Revisit the range limits if production action-token configuration changes.

## References

Technical references:

- [Keycloak source, LinkExpirationFormatterMethod (26.8.1)](https://github.com/keycloak/keycloak/blob/26.8.1/services/src/main/java/org/keycloak/theme/beans/LinkExpirationFormatterMethod.java)
- [Java 17 MessageFormat](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/text/MessageFormat.html)
- [Java 17 ChoiceFormat](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/text/ChoiceFormat.html)
- [Babel unit formatting API](https://babel.pocoo.org/en/latest/api/units.html)
- [Unicode CLDR plural rules](https://cldr.unicode.org/index/cldr-spec/plural-rules)

Linguistic references and further review resources:

- [An Caighdeán Oifigiúil, Chapter 9: numerals](https://grammar.ie/caighdean/9/), including section 9.3 on counting forms.
- [An Gúm, Stíl Tí, Appendix A](https://forasnagaeilge.ie/angum/wp-content/uploads/sites/5/2021/08/Stil-Ti-an-Ghuim.pdf#page=24), numeral and mutation conventions.
- [European Commission guidelines for translating EU documents into Irish](https://knowledge-centre-translation-interpretation.ec.europa.eu/en/resources-translating-eu-documents/guidelines-translating-eu-documents-irish), including terminology and corpus resources.
- [National Council for the Maltese Language](https://kunsilltalmalti.gov.mt/), further reference for Maltese numeral orthography. The precise supporting rule should be recorded during linguistic review.

The linguistic links are retained from the migration investigation or supplied as further review resources; their exact applicability to every generated form has not been independently rechecked for this document.
