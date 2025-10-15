

import pytest
from app.utils.preprocessing import (
    clean_name,
    remove_arabic_diacritics,
    normalize_arabic_text,
    validate_gender
)


class TestCleanName:

    
    def test_basic_cleaning(self):
        assert clean_name('  John  ') == 'john'
        assert clean_name('JOHN') == 'john'
        assert clean_name('John') == 'john'
    
    def test_multiple_spaces(self):
        assert clean_name('John   Doe') == 'john doe'
        assert clean_name('John  \t  Doe') == 'john doe'
    
    def test_arabic_diacritics_removal(self):
        assert clean_name('مُحَمَّد', 'ar') == 'محمد'
        assert clean_name('فَاطِمَة', 'ar') == 'فاطمه'
    
    def test_arabic_normalization(self):
        assert 'فاطمه' in clean_name('فاطمة', 'ar')
        assert 'علي' in clean_name('على', 'ar')
    
    def test_number_removal(self):

        assert clean_name('John123') == 'john'
        assert clean_name('Sarah2024') == 'sarah'
        assert clean_name('محمد123') == 'محمد'
        assert clean_name('Test 456 Name') == 'test name'
    
    def test_special_character_removal(self):

        assert clean_name('John@Doe') == 'johndoe'
        assert clean_name('Sarah#Smith') == 'sarahsmith'
        assert clean_name('Test!Name') == 'testname'
        assert clean_name('Name$123%') == 'name'

        assert clean_name("O'Brien") == "o'brien"
        assert clean_name('Jean-Claude') == 'jean-claude'
        assert clean_name("D'Angelo") == "d'angelo"
    
    def test_mixed_cleanup(self):
        assert clean_name('  John123@Doe!!  ') == 'johndoe'
        assert clean_name('محمد123@#$') == 'محمد'
        assert clean_name("O'Brien 2024!!!") == "o'brien"


class TestArabicProcessing:
    
    def test_remove_diacritics(self):
        text_with_diacritics = 'مُحَمَّد'
        text_without = remove_arabic_diacritics(text_with_diacritics)
        assert 'ُ' not in text_without
        assert 'َ' not in text_without
        assert 'محمد' == text_without
    
    def test_normalize_arabic(self):
        assert 'ه' in normalize_arabic_text('ة')
        assert 'ي' in normalize_arabic_text('ى')


class TestValidateGender:
    
    def test_valid_genders(self):

        assert validate_gender('male') == 'male'
        assert validate_gender('MALE') == 'male'
        assert validate_gender('m') == 'male'
        assert validate_gender('female') == 'female'
        assert validate_gender('FEMALE') == 'female'
        assert validate_gender('f') == 'female'
    
    def test_invalid_genders(self):

        assert validate_gender('unknown') == 'unknown'
        assert validate_gender('other') == 'unknown'
        assert validate_gender('') == 'unknown'

