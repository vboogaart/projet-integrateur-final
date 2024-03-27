import unittest
from language_identifier import LanguageIdentifier, LanguageTag
from fr_to_en_translator import FrToEnTranslator


__author__:   str = "Équipe de développement BrainInnov inc."
__version__:  str = "1.0.0"


class TestConstant:
    PARENT_PATH: str = './test-samples/'
    ENGLISH_SAMPLE_REPORT_PATH: str = PARENT_PATH + 'english-report.txt'
    FRENCH_SAMPLE_REPORT_PATH: str = PARENT_PATH + 'french-report.txt'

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
    LANGUAGE_IDENTIFIER: LanguageIdentifier = LanguageIdentifier()

    def test_only_french(self) -> None:
        """
        Tests language identifier for only French text.
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.identify_language(TestConstant.FRENCH_SAMPLE_REPORT),
                         LanguageTag.FRENCH)

    def test_only_english(self):
        """
        Tests language identifier for only English text.
        """
        self.assertEqual(TestLanguageIdentifier.LANGUAGE_IDENTIFIER.identify_language(TestConstant.FRENCH_SAMPLE_REPORT),
                         LanguageTag.FRENCH)


if __name__ == "__main__":
    unittest.main()
