import unittest
from translation_choice import generate_choice_format


class ChoiceFormatTest(unittest.TestCase):
    def test_invariant(self):
        self.assertEqual(generate_choice_format(['uur'] * 5, fallback='uur'), 'uur')

    def test_singular_plural(self):
        self.assertEqual(generate_choice_format(['hours', 'hour', 'hours', 'hours'], fallback='hours'), '{0,choice,0#hours|1#hour|2#hours}')

    def test_recurring_forms(self):
        forms = ['minut', 'minuta'] + ['minuty'] * 3 + ['minut'] * 17 + ['minuty'] * 3
        self.assertEqual(generate_choice_format(forms, fallback='minut'), '{0,choice,0#minut|1#minuta|2#minuty|5#minut|22#minuty|25#minut}')

    def test_distinct_fallback(self):
        self.assertEqual(generate_choice_format(['a', 'a'], fallback='b'), '{0,choice,0#a|2#b}')

    def test_unicode_and_spaces(self):
        self.assertEqual(generate_choice_format(['oră', 'de ore'], fallback='de ore'), '{0,choice,0#oră|1#de ore}')

    def test_invalid_input(self):
        for forms, fallback in [([], 'a'), ('abc', 'a'), ([''], 'a'), (['a'], ''), (['a|b'], 'a'), (['a'], "a'b"), (['a\nb'], 'a')]:
            with self.subTest(forms=forms, fallback=fallback):
                with self.assertRaises(ValueError):
                    generate_choice_format(forms, fallback=fallback)


if __name__ == '__main__':
    unittest.main()
