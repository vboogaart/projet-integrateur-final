import unittest
import os
from random import shuffle
from language_identifier import LanguageIdentifier, LanguageTag
from fr_to_en_translator import FrToEnTranslator


__author__: str = "Équipe de développement BrainInnov inc."
__version__: str = "1.0.0"


class TestConstant:
    PARENT_PATH: str = os.path.join(os.getcwd(),
                                    'models',
                                    'translate',
                                    'test-samples')
    ENGLISH_SAMPLE_REPORT_PATH: str = os.path.join(PARENT_PATH,
                                                   'english-report.txt')
    FRENCH_SAMPLE_REPORT_PATH: str = os.path.join(PARENT_PATH,
                                                  'french-report.txt')

    @staticmethod
    def _load_file_as_string(file_path) -> str:
        """
        Loads a file as a string.

        Args:
            file_path (str): Path to the file.
        """
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()

    ENGLISH_SAMPLE_REPORT: str = _load_file_as_string(
        ENGLISH_SAMPLE_REPORT_PATH)
    FRENCH_SAMPLE_REPORT: str = _load_file_as_string(
        FRENCH_SAMPLE_REPORT_PATH)


class TestLanguageIdentifier(unittest.TestCase):
    """
    Tests the language identifier model to identify its bias (now known as towards the French language).
    """
    LANGUAGE_IDENTIFIER: LanguageIdentifier = LanguageIdentifier()

    @staticmethod
    def _do_equilibrium(n_french_batches: int, n_english_batches: int) -> str:
        """
        Creates an equilibrium of French and English texts.

        Args:
            n_french_batches (int): Number of French batches.
            n_english_batches (int): Number of English batches.

        Returns:
            str: Equilibrium text.
        """
        max_len: int = min(len(TestConstant.FRENCH_SAMPLE_REPORT),
                           len(TestConstant.ENGLISH_SAMPLE_REPORT))
        splitted_french_samples: list[str] = TestConstant.FRENCH_SAMPLE_REPORT[:max_len].split(
            ' ')
        splitted_english_samples: list[str] = TestConstant.ENGLISH_SAMPLE_REPORT[:max_len].split(
            ' ')

        concat_samples: list[str] = splitted_french_samples * \
            n_french_batches + splitted_english_samples * n_english_batches
        shuffle(concat_samples)

        return ''.join(concat_samples)

    def test_100_percent_french(self) -> None:
        """
        Tests language identifier for only French text.
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.apply_single_language_identification(TestConstant.FRENCH_SAMPLE_REPORT),  # noqa: E501
                         LanguageTag.FRENCH)

    def test_100_percent_english(self) -> None:
        """
        Tests language identifier for only English text.
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.apply_single_language_identification(TestConstant.ENGLISH_SAMPLE_REPORT),  # noqa: E501
                         LanguageTag.ENGLISH)

    def test_66_percent_french(self) -> None:
        """
        Tests language identifier for 66.67% of French texts.
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.apply_single_language_identification(TestLanguageIdentifier._do_equilibrium(2, 1)),  # noqa: E501
                         LanguageTag.FRENCH)

    def test_66_percent_english(self) -> None:
        """
        Tests language identifier for 66.67% of English texts.
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.apply_single_language_identification(TestLanguageIdentifier._do_equilibrium(1, 2)),  # noqa: E501
                         LanguageTag.ENGLISH)

    def test_55_percent_french(self) -> None:
        """
        Tests language identifier for 55.56% of French texts.
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.apply_single_language_identification(TestLanguageIdentifier._do_equilibrium(5, 4)),  # noqa: E501
                         LanguageTag.FRENCH)

    def test_63_percent_english(self) -> None:
        """
        Tests language identifier for 62.50% of English texts.
        This is the current cap for the English language.
        Let's restrain this margin by maximizing the French language's margin!
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.apply_single_language_identification(TestLanguageIdentifier._do_equilibrium(3, 5)),  # noqa: E501
                         LanguageTag.ENGLISH)

    def test_50_percent_french(self) -> None:
        """
        Tests language identifier for 50.00% of French texts.
        This means that our dataset is biased towards the French language.
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.apply_single_language_identification(TestLanguageIdentifier._do_equilibrium(7, 7)),  # noqa: E501
                         LanguageTag.FRENCH)

    def test_47_percent_french(self) -> None:
        """
        Tests language identifier for 46.67% of French texts.
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.apply_single_language_identification(TestLanguageIdentifier._do_equilibrium(7, 8)),  # noqa: E501
                         LanguageTag.FRENCH)

    def test_44_percent_french(self) -> None:
        """
        Tests language identifier for 43.75% of French texts.
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.apply_single_language_identification(TestLanguageIdentifier._do_equilibrium(7, 9)),  # noqa: E501
                         LanguageTag.FRENCH)

    def test_lowest_percent_french(self) -> None:
        """
        Tests language identifier for 43.02% of French texts.
        Lowest the classifier can achieve with 2 decimal points.
        Thus the bias of this model is 6.98% towards the French language more than the English language.
        All proportions are respected, but perhaps meanings transcend mere words.
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.apply_single_language_identification(TestLanguageIdentifier._do_equilibrium(4302, 5698)),  # noqa: E501
                         LanguageTag.FRENCH)

    def _test_ensure_perfect_randomness_integrity(self, n_retries: int = 10000) -> None:
        """
        Runs all the previous tests 'n_retries' times to ensure randomness integrity (convergence).

        Args:
            n_retries (int): Number of retries.
        """
        for _ in range(n_retries):
            self.test_100_percent_french()
            self.test_100_percent_english()
            self.test_66_percent_french()
            self.test_66_percent_english()
            self.test_55_percent_french()
            self.test_63_percent_english()
            self.test_50_percent_french()
            self.test_47_percent_french()
            self.test_44_percent_french()
            self.test_lowest_percent_french()


class TestTranslate(unittest.TestCase):
    """
    Tests the translation model to validate maximum number of entry tokens.
    """
    FR_TO_EN_TRANSLATOR: FrToEnTranslator = FrToEnTranslator()

    def test_maximum_sole_token(self) -> None:
        """
        Tests the maximum number of tokens possible to inject for a collection of sole French token.
        This confirms us that:
        - Lower bound is: 319 chars.
        - Upper bound is: 375 chars.
        Therefore, choosing an inner batch boundary of 300 chars is a good choice.
        """
        sample_french_sentences: list[str] = [
            'Bonjour, comment ça va ? ',
            'Pardonnez-moi, mon cher ami. ',
        ]
        sample_english_translations: list[str] = [
            'hello, how are you?',
            'forgive me, my dear friend.',
        ]
        max_multiplier: list[int] = [
            15,
            11,
        ]
        expected_counts: list[int] = [
            14,
            11,
        ]

        for i, sample_french_sentence in enumerate(sample_french_sentences):
            self.assertEqual(TestTranslate.FR_TO_EN_TRANSLATOR.do_single_translate(sample_french_sentence * max_multiplier[i],  # noqa: E501
                                                                                   bypass_security=True).lower().count(sample_english_translations[i]),  # noqa: E501
                             expected_counts[i])


if __name__ == "__main__":
    unittest.main()
