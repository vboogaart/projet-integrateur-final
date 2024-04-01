from enum import Enum

class Language(Enum):
    ENGLISH = 'ENGLISH'
    FRENCH = 'FRENCH'
    OTHER = 'OTHER'


LABEL_TO_LANGUAGE = {
    '__label__en': Language.ENGLISH,
    '__label__fr': Language.FRENCH
}

class UnsupportedLanguage(Exception):
    pass
