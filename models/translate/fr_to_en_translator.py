# Source: https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-fr-en


from transformers import MarianMTModel, MarianTokenizer
import os


__author__:   str = "Équipe de développement BrainInnov inc."
__version__:  str = "1.0.0"


class FrToEnTranslator:
    """
    French to English Translator using Helsinki-NLP/opus-mt-tc-big-fr-en model.
    """
    DIR_HIERARCHY: str = os.path.join(os.getcwd(),
                                      "models",
                                      "assets",
                                      "data",
                                      "safetensors",
                                      "translate")
    MAX_BATCH_SIZE: int = 50

    def __init__(self) -> None:
        """
        Initializes the model and tokenizer.
        """
        self.tokenizer_ = MarianTokenizer.from_pretrained(
            FrToEnTranslator.DIR_HIERARCHY)
        self.model_ = MarianMTModel.from_pretrained(
            FrToEnTranslator.DIR_HIERARCHY)

    def do_single_translate(self, text: str) -> str:
        """
        Single translation of a text.
        
        Args:
            text (str): Text to be translated.
            
        Returns:
            str: Translated text.
        """
        if len(text) > FrToEnTranslator.MAX_BATCH_SIZE:
            raise ValueError("Security Flag: Text should not exceed 50 words.")

        tokenized_text = self.tokenizer_(text, 
                                         return_tensors="pt", 
                                         padding=True)
        translated = self.model_.generate(**tokenized_text)

        return "".join([self.tokenizer_.decode(t, 
                                               skip_special_tokens=True) for t in translated])

    def do_batch_translate(self, texts: list[str]) -> list[str]:
        """
        Batch translation of texts.
        
        Args:
            texts (list[str]): List of texts to be translated.
        
        Returns:
            list[str]: List of translated texts.
        """
        return [self.do_single_translate(text) for text in texts]


# Example Usage
if __name__ == "__main__":
    # Should be Singleton-instanciated
    frToEnTranslator: FrToEnTranslator = FrToEnTranslator()

    # Single Translation
    sample_text: str = "Bonjour, comment ça va ?"
    print(f"Translated Text: 
          {frToEnTranslator.do_single_translate(sample_text)}")

    # Batch Translation
    sample_texts: list[str] = ["Bonjour, comment ça va ?",
                               "Comment ça va ?",
                               "Comment vas-tu ?"]
    print(f"Translated Texts: 
          {frToEnTranslator.do_batch_translate(sample_texts)}")
