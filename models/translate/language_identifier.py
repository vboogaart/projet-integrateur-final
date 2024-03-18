# Source: https://fasttext.cc/docs/en/language-identification.html


import fasttext
import os


__author__:   str = "Équipe de développement BrainInnov inc."
__version__:  str = "1.0.0"


class LanguageLabels:
    ENGLISH: 	str = '__label__en'
    FRENCH: 	str = '__label__fr'


class LanguageTags:
    ENGLISH: 	str = 'English'
    FRENCH: 	str = 'French'
    OTHER: 		str = 'Other'


class LanguageIdentifier:

    MODEL_NAME: str = 'lid.176.bin'
    DIR_HIERARCHY: str = os.path.join(
        os.getcwd(), "models", "assets", "data", "safetensors", "language_id")

    def __init__(self) -> None:
        self.model_ = fasttext.load_model(os.path.join(
            LanguageIdentifier.DIR_HIERARCHY, LanguageIdentifier.MODEL_NAME))

    def identify_language(self, text: str) -> str:
        cleaned_text = text.replace('\n', ' ')
        predictions = self.model_.predict(cleaned_text)
        return predictions[0][0]

    def apply_single_language_identification(self, text: str) -> str:
        match self.identify_language(text):
            case LanguageLabels.ENGLISH:
                return LanguageTags.ENGLISH
            case LanguageLabels.FRENCH:
                return LanguageTags.FRENCH
            case _:
                return LanguageTags.OTHER

    def apply_batch_language_identification(self, texts: list[str]) -> list[str]:
        return [self.apply_single_language_identification(text) for text in texts]


# Example Usage
if __name__ == "__main__":
    # Should be Singleton-instanciated
    language_identifier: LanguageIdentifier = LanguageIdentifier()

    # Single Language Identification
    sample_text: str = "Bonjour, comment ça va ?"
    print(f"Text: {sample_text} is in {language_identifier.apply_single_language_identification(sample_text)} language.")

    # Batch Language Identification
    sample_texts: list[str] = ["Hello, how are you?",
                               "Bonjour, comment ça va ?",
                               "Hola, cómo estás?"]
    print(f"Texts: {sample_texts} are in {language_identifier.apply_batch_language_identification(sample_texts)} languages.")
