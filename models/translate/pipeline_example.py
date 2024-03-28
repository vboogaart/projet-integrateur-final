from language_identifier import LanguageIdentifier, LanguageTag
from fr_to_en_translator import FrToEnTranslator


__author__:   str = "Équipe de développement BrainInnov inc."
__version__:  str = "1.0.0"


if __name__ == "__main__":
    # Example Usage Integrating Whole Pipeline
    language_identifier: LanguageIdentifier = LanguageIdentifier()
    frToEnTranslator: FrToEnTranslator = FrToEnTranslator()

    # English Text
    english_text: str = "Hello, how are you?"
    is_french: bool = \
        language_identifier.apply_single_language_identification(
            english_text) == LanguageTag.FRENCH

    print('Is this French?', is_french)

    if (is_french):
        print(f"Translated Text: \
              {frToEnTranslator.do_single_translate(english_text)}")

    # French Text
    french_text: str = "Bonjour, comment ça va ?"

    is_french: bool = language_identifier.apply_single_language_identification(
        french_text) == LanguageTag.FRENCH

    print('Is this French?',
          is_french)

    if (is_french):
        print(f"Translated Text: \
              {frToEnTranslator.do_single_translate(english_text)}")
