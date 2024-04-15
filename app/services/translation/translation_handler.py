import math
from transformers import MarianMTModel, MarianTokenizer, TranslationPipeline
import fasttext
from languages import Language, LABEL_TO_LANGUAGE, UnsupportedLanguage
from task_progression import update_status
from file_status import FileProcessStatus

DEFAULT_CHUNK_SIZE = math.ceil(128 * 3 / 4)  # 4 tokens for 3 words
LANG_DETECT_MODEL_PATH = "model/lid.176.bin"
TRANSLATION_MODEL_PATH = "model/translate"


class TranslationHandler:
    def __init__(self, batch_size):
        self.language_detector = fasttext.load_model(LANG_DETECT_MODEL_PATH)

        self.translator = MarianMTModel.from_pretrained(TRANSLATION_MODEL_PATH)
        self.translator_tokenizer = MarianTokenizer.from_pretrained(
            TRANSLATION_MODEL_PATH
        )

        self.translate_pipe = TranslationPipeline(
            model=self.translator,
            tokenizer=self.translator_tokenizer,
            batch_size=batch_size,
        )

    def translate(self, text, file_id: str):
        """
        Translates the given text using the specified file ID.

        Args:
            text (str): The text to be translated.
            file_id (str): The ID of the file being translated.

        Returns:
            tuple: A tuple containing the translated text and the language scores of the text chunks.
        """
        update_status(file_id, FileProcessStatus.TRANSLATION)
        chunks = self._split_text(text)

        update_status(file_id, FileProcessStatus.TRANSLATION, 10)
        chunk_lang_scores = self._detect_text_language(chunks)

        if not self._are_chunk_languages_valid(chunk_lang_scores):
            raise UnsupportedLanguage("Unsupported Language")
        update_status(file_id, FileProcessStatus.TRANSLATION, 30)
        translated_chunks = self._translate_chunks(chunk_lang_scores, file_id)
        update_status(file_id, FileProcessStatus.TRANSLATION, 90)
        translation = self._merge_translated_chunks(translated_chunks)
        update_status(file_id, FileProcessStatus.TRANSLATION, 100)
        update_status(file_id, FileProcessStatus.WAITING_FOR_INFERENCE)
        return translation, chunk_lang_scores

    def _split_text(self, text: str, text_size=DEFAULT_CHUNK_SIZE) -> list[str]:
        """
        Splits the given text into chunks of a specified size.

        Args:
            text (str): The text to be split.
            text_size (int, optional): The size of each chunk. Defaults to DEFAULT_CHUNK_SIZE.

        Returns:
            list[str]: A list of text chunks.

        """
        words = text.split(" ")
        chunks = []
        chunk = []
        for word in words:
            chunk.append(word)

            if len(chunk) != text_size:
                continue

            text_chunk = " ".join(chunk)
            chunk = []

            chunks.append(text_chunk)

        text_chunk = " ".join(chunk)
        chunks.append(text_chunk)

        return chunks

    def _are_chunk_languages_valid(self, chunk_languages_scores: list[dict]):
        """
        Check if the languages in the given list of chunk languages scores are valid.

        Args:
            chunk_languages_scores (list[dict]): A list of dictionaries representing
                the scores of different languages for each chunk.

        Returns:
            bool: True if all the languages are valid, False otherwise.
        """
        for chunk in chunk_languages_scores:
            if chunk["language"]["label"] == Language.OTHER.value:
                return False
        return True

    def _detect_text_language(self, chunks: list[str]) -> list[dict]:
        """
        Detects the language of each text chunk in the given list.

        Args:
            chunks (list[str]): A list of text chunks.

        Returns:
            list[dict]: A list of dictionaries containing the text chunk and its detected language.
        """
        return [
            {"text": chunk, "language": self._detect_language(chunk)}
            for chunk in chunks
        ]

    def _detect_language(self, text: str) -> dict[str, str]:
        """
        Detects the language of the given text.

        Args:
            text (str): The text to detect the language of.

        Returns:
            dict[str, str]: A dictionary containing the detected language label and score.
                The dictionary has the following keys:
                - 'label': The language label.
                - 'score': The confidence score of the detected language.
        """
        cleaned_text = text.replace("\n", " ")
        [(label)], (prob) = self.language_detector.predict(cleaned_text)

        language = LABEL_TO_LANGUAGE.get(label, Language.OTHER).value

        return {"label": language, "score": prob[0].item()}

    def _translate_chunks(self, chunk_language_scores: dict, file_id: str) -> list[str]:
        """
        Translates the chunks of text in the given language scores dictionary.

        Args:
            chunk_language_scores (dict): A dictionary containing the language scores for each chunk.
            file_id (str): The ID of the file.

        Returns:
            list[str]: A list of translated chunks.
        """
        chunk_idx_to_translate = [
            idx
            for idx, chunk in enumerate(chunk_language_scores)
            if chunk["language"]["label"] == Language.FRENCH.value
        ]

        translated_texts = self.translate_pipe(
            [chunk_language_scores[idx]["text"] for idx in chunk_idx_to_translate]
        )
        translated_chunks = [chunk["text"] for chunk in chunk_language_scores]

        for idx, translated_text in zip(chunk_idx_to_translate, translated_texts):
            translated_chunks[idx] = translated_text["translation_text"]

        return translated_chunks

    def _merge_translated_chunks(self, translated_chunks: list[str]) -> str:
        """
        Merge a list of translated chunks into a single string.

        Args:
            translated_chunks (list[str]): A list of translated chunks.

        Returns:
            str: The merged string.

        """
        return " ".join(translated_chunks)
