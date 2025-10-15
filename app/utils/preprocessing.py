

import re
import pandas as pd
from typing import Optional


try:
    from camel_tools.utils.normalize import (
        normalize_alef_maksura_ar,
        normalize_teh_marbuta_ar,
        normalize_alef_ar
    )
    HAS_CAMEL_TOOLS = True
except ImportError:
    HAS_CAMEL_TOOLS = False

    def normalize_teh_marbuta_ar(text: str) -> str:

        return text.replace('\u0629', '\u0647')  # ة → ه
    
    def normalize_alef_maksura_ar(text: str) -> str:

        return text.replace('\u0649', '\u064a')  # ى → ي
    
    def normalize_alef_ar(text: str) -> str:

        # أ إ آ → ا
        text = text.replace('\u0623', '\u0627')  # أ → ا
        text = text.replace('\u0625', '\u0627')  # إ → ا
        text = text.replace('\u0622', '\u0627')  # آ → ا
        return text


def remove_arabic_diacritics(text: str) -> str:

    diacritics_pattern = re.compile(
        r'[\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E8\u06EA-\u06ED]'
    )
    return diacritics_pattern.sub('', text)


def normalize_arabic_text(text: str) -> str:

    text = normalize_teh_marbuta_ar(text)
    text = normalize_alef_maksura_ar(text)
    text = normalize_alef_ar(text)
    return text


def clean_name(name: str, language: Optional[str] = None) -> str:

    name = name.strip().lower()
    

    name = re.sub(r'\d+', '', name)
    

    name = re.sub(r'[^\w\s\'-]', '', name, flags=re.UNICODE)
    

    name = re.sub(r'\s+', ' ', name)
    

    if language == 'ar' or _is_arabic(name):
        name = remove_arabic_diacritics(name)
        name = normalize_arabic_text(name)
    

    name = name.strip()
    
    return name


def _is_arabic(text: str) -> bool:

    arabic_pattern = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]')
    return bool(arabic_pattern.search(text))


def load_dataset(path: str) -> pd.DataFrame:

    try:
        df = pd.read_csv(path)
    except FileNotFoundError:
        raise FileNotFoundError(f'Dataset not found at: {path}')
    

    required_columns = ['name', 'gender']
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        raise ValueError(
            f'Missing required columns: {missing_columns}. '
            f'Expected columns: {required_columns}'
        )
    

    df['name'] = df['name'].apply(clean_name)
    

    if 'frequency' in df.columns:
        df = df.sort_values('frequency', ascending=False)
    
    df = df.drop_duplicates(subset=['name'], keep='first')
    

    df['gender'] = df['gender'].str.lower()
    
    return df


def validate_gender(gender: str) -> str:

    gender = gender.lower().strip()
    
    valid_genders = {
        'male': 'male',
        'm': 'male',
        'man': 'male',
        'boy': 'male',
        'female': 'female',
        'f': 'female',
        'woman': 'female',
        'girl': 'female',
    }
    
    return valid_genders.get(gender, 'unknown')

