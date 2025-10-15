

import re
from typing import Literal, Optional
from langdetect import detect, LangDetectException


LanguageCode = Literal['ar', 'en', 'unknown']


def has_arabic_characters(text: str) -> bool:

    arabic_pattern = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]')
    return bool(arabic_pattern.search(text))


def has_latin_characters(text: str) -> bool:

    latin_pattern = re.compile(r'[a-zA-Z]')
    return bool(latin_pattern.search(text))


def detect_language_by_script(text: str) -> LanguageCode:

    if has_arabic_characters(text):
        return 'ar'
    elif has_latin_characters(text):
        return 'en'
    else:
        return 'unknown'


def detect_language_with_langdetect(text: str) -> Optional[str]:

    try:
        lang = detect(text)
        return lang
    except LangDetectException:
        return None


def detect_language(text: str, use_fallback: bool = True) -> LanguageCode:

    if not text or not text.strip():
        return 'unknown'
    

    detected_lang = detect_language_with_langdetect(text)
    

    if detected_lang:
        if detected_lang == 'ar':
            return 'ar'
        elif detected_lang in ['en', 'es', 'fr', 'de', 'it', 'pt']:

            return 'en'
    

    if use_fallback:
        return detect_language_by_script(text)
    
    return 'unknown'


def is_mixed_language(text: str) -> bool:
    return has_arabic_characters(text) and has_latin_characters(text)


def get_dominant_language(text: str) -> LanguageCode:

    if not is_mixed_language(text):
        return detect_language(text)
    

    arabic_count = len(re.findall(
        r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]',
        text
    ))
    latin_count = len(re.findall(r'[a-zA-Z]', text))
    
    if arabic_count > latin_count:
        return 'ar'
    elif latin_count > arabic_count:
        return 'en'
    else:
        return detect_language(text)

