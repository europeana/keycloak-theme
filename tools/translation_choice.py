"""Compile integer-indexed literal forms into Java MessageFormat patterns."""

from collections.abc import Sequence


def generate_choice_format(forms: Sequence[str], *, fallback: str) -> str:
    """Compile forms[n] for 0 <= n < len(forms), with an explicit tail.

    Only nonnegative integer arguments are supported. Literal forms containing
    MessageFormat/ChoiceFormat metacharacters are deliberately rejected.
    """
    if isinstance(forms, (str, bytes)) or not forms:
        raise ValueError('Expected a nonempty sequence of forms')
    for form in (*forms, fallback):
        if not isinstance(form, str) or not form.strip():
            raise ValueError('Forms must be nonempty strings')
        if any(char in form for char in "'{}|#<≤"):
            raise ValueError(f'Unsupported formatting character in {form!r}')
        if any(char in form for char in '\r\n\t'):
            raise ValueError(f'Unsupported whitespace in {form!r}')

    boundaries = [(0, forms[0])]
    for n, form in enumerate(forms[1:], start=1):
        if form != boundaries[-1][1]:
            boundaries.append((n, form))
    if fallback != boundaries[-1][1]:
        boundaries.append((len(forms), fallback))

    if len(boundaries) == 1:
        return boundaries[0][1]
    return '{0,choice,' + '|'.join(
        f'{n}#{form}' for n, form in boundaries
    ) + '}'
