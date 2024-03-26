# Source: https://fasttext.cc/docs/en/language-identification.html


import fasttext
import os


__author__:   str = "Équipe de développement BrainInnov inc."
__version__:  str = "1.0.0"


class LanguageLabel:
    """
    Provides the language labels for the model.
    """
    ENGLISH: str = '__label__en'
    FRENCH: str = '__label__fr'


class LanguageTag:
    """
    Provides the language tags for the model.
    """
    ENGLISH: str = 'English'
    FRENCH: str = 'French'
    OTHER: str = 'Other'


class LanguageIdentifier:
    """
    Helps identify the language of a given text.
    """
    MODEL_NAME: str = 'lid.176.bin'
    DIR_HIERARCHY: str = os.path.join(os.getcwd(),
                                      "models",
                                      "assets",
                                      "data",
                                      "safetensors",
                                      "language_id")

    def __init__(self) -> None:
        """
        Initializes the model.
        """
        self.model_ = fasttext.load_model(os.path.join(LanguageIdentifier.DIR_HIERARCHY,
                                                       LanguageIdentifier.MODEL_NAME))

    def identify_language(self, text: str) -> str:
        """
        Identifies the language of a given text.

        Args:
            text (str): Text to identify the language of.

        Returns:
            str: The language label of the given text.
        """
        cleaned_text = text.replace('\n', ' ')
        predictions = self.model_.predict(cleaned_text)
        return predictions[0][0]

    def apply_single_language_identification(self, text: str) -> str:
        """
        Applies language identification to a single text.

        Args:
            text (str): Text to identify the language of.

        Returns:
            str: The language tag of the given text.
        """
        match self.identify_language(text):
            case LanguageLabel.ENGLISH:
                return LanguageTag.ENGLISH
            case LanguageLabel.FRENCH:
                return LanguageTag.FRENCH
            case _:
                return LanguageTag.OTHER

    def apply_batch_language_identification(self, texts: list[str]) -> list[str]:
        """
        Applies language identification to a batch of texts.

        Args:
            texts (list[str]): List of texts to identify the language of.

        Returns:
            list[str]: List of language tags of the given texts.
        """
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
