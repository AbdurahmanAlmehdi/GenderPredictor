
import pytest
from app.utils.language_detection import (
    has_arabic_characters,
    has_latin_characters,
    detect_language,
    is_mixed_language,
    get_dominant_language
)


class TestCharacterDetection:

    
    def test_has_arabic_characters(self):

        assert has_arabic_characters('محمد')
        assert has_arabic_characters('Hello محمد')
        assert not has_arabic_characters('Hello')
        assert not has_arabic_characters('123')
    
    def test_has_latin_characters(self):

        assert has_latin_characters('John')
        assert has_latin_characters('محمد John')
        assert not has_latin_characters('محمد')
        assert not has_latin_characters('123')


class TestLanguageDetection:

    
    def test_arabic_detection(self):

        assert detect_language('محمد') == 'ar'
        assert detect_language('فاطمة') == 'ar'
        assert detect_language('عبدالله') == 'ar'
    
    def test_english_detection(self):

        assert detect_language('John') == 'en'
        assert detect_language('Sarah') == 'en'
        assert detect_language('Michael') == 'en'
    
    def test_empty_string(self):

        assert detect_language('') == 'unknown'
        assert detect_language('   ') == 'unknown'


class TestMixedLanguage:

    
    def test_is_mixed_language(self):

        assert is_mixed_language('محمد John')
        assert is_mixed_language('Sara سارة')
        assert not is_mixed_language('محمد')
        assert not is_mixed_language('John')
    
    def test_get_dominant_language(self):

        result = get_dominant_language('محمد علي J')
        assert result == 'ar'
        

        result = get_dominant_language('John Michael م')
        assert result == 'en'

