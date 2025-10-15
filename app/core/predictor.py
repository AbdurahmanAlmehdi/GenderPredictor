

from typing import Dict, List, Optional, Literal
import pandas as pd
from dataclasses import dataclass

from app.utils.preprocessing import clean_name
from app.utils.language_detection import detect_language, LanguageCode
from app.utils.similarity import (
    match_name_in_dataframe,
    calculate_confidence,
    find_best_match
)


GenderType = Literal['male', 'female', 'unknown']


@dataclass
class PredictionResult:

    input_name: str
    gender: GenderType
    confidence: float
    language: LanguageCode
    matched_name: Optional[str] = None
    frequency: Optional[int] = None


class GenderPredictor:

    
    def __init__(
        self,
        arabic_dataset: pd.DataFrame,
        english_dataset: pd.DataFrame,
        default_threshold: float = 70.0
    ):

        self.arabic_dataset = arabic_dataset
        self.english_dataset = english_dataset
        self.default_threshold = default_threshold
        

        self.arabic_max_freq = self._get_max_frequency(arabic_dataset)
        self.english_max_freq = self._get_max_frequency(english_dataset)
        

        self._cache: Dict[str, PredictionResult] = {}
    
    def _get_max_frequency(self, df: pd.DataFrame) -> Optional[int]:

        if 'frequency' in df.columns and not df.empty:
            return df['frequency'].max()
        return None
    
    def predict(
        self,
        name: str,
        threshold: Optional[float] = None,
        language_hint: Optional[LanguageCode] = None
    ) -> PredictionResult:

        if threshold is None:
            threshold = self.default_threshold
        

        cache_key = f'{name}:{threshold}:{language_hint}'
        if cache_key in self._cache:
            return self._cache[cache_key]
        

        original_name = name
        cleaned_name = clean_name(name)
        
        if not cleaned_name:
            return PredictionResult(
                input_name=original_name,
                gender='unknown',
                confidence=0.0,
                language='unknown'
            )
        

        language = language_hint if language_hint else detect_language(cleaned_name)

        if language == 'ar':
            dataset = self.arabic_dataset
            max_freq = self.arabic_max_freq
        elif language == 'en':
            dataset = self.english_dataset
            max_freq = self.english_max_freq
        else:

            return self._predict_unknown_language(
                original_name,
                cleaned_name,
                threshold
            )
        

        result = self._match_in_dataset(
            original_name,
            cleaned_name,
            dataset,
            language,
            max_freq,
            threshold
        )
        

        self._cache[cache_key] = result
        
        return result
    
    def _match_in_dataset(
        self,
        original_name: str,
        cleaned_name: str,
        dataset: pd.DataFrame,
        language: LanguageCode,
        max_freq: Optional[int],
        threshold: float
    ) -> PredictionResult:

        exact_match = dataset[dataset['name'] == cleaned_name]
        
        if not exact_match.empty:
            row = exact_match.iloc[0]
            frequency = row.get('frequency', None)
            
            return PredictionResult(
                input_name=original_name,
                gender=row['gender'],
                confidence=100.0,
                language=language,
                matched_name=row['name'],
                frequency=frequency
            )
        

        names_list = dataset['name'].tolist()
        match = find_best_match(cleaned_name, names_list)
        
        if not match or match[1] < threshold:
            return PredictionResult(
                input_name=original_name,
                gender='unknown',
                confidence=0.0,
                language=language
            )
        

        matched_name = match[0]
        similarity_score = match[1]
        matched_row = dataset[dataset['name'] == matched_name].iloc[0]
        

        frequency = matched_row.get('frequency', None)
        confidence = calculate_confidence(
            similarity_score,
            frequency,
            max_freq
        )
        
        return PredictionResult(
            input_name=original_name,
            gender=matched_row['gender'],
            confidence=confidence,
            language=language,
            matched_name=matched_name,
            frequency=frequency
        )
    
    def _predict_unknown_language(
        self,
        original_name: str,
        cleaned_name: str,
        threshold: float
    ) -> PredictionResult:

        ar_result = self._match_in_dataset(
            original_name,
            cleaned_name,
            self.arabic_dataset,
            'ar',
            self.arabic_max_freq,
            threshold
        )
        

        en_result = self._match_in_dataset(
            original_name,
            cleaned_name,
            self.english_dataset,
            'en',
            self.english_max_freq,
            threshold
        )
        
  
        if ar_result.confidence >= en_result.confidence:
            return ar_result
        else:
            return en_result
    
    def predict_batch(
        self,
        names: List[str],
        threshold: Optional[float] = None
    ) -> List[PredictionResult]:

        return [self.predict(name, threshold) for name in names]
    
    def get_statistics(self) -> Dict[str, any]:

        return {
            'arabic_dataset': {
                'total_names': len(self.arabic_dataset),
                'male_names': len(
                    self.arabic_dataset[self.arabic_dataset['gender'] == 'male']
                ),
                'female_names': len(
                    self.arabic_dataset[self.arabic_dataset['gender'] == 'female']
                ),
            },
            'english_dataset': {
                'total_names': len(self.english_dataset),
                'male_names': len(
                    self.english_dataset[self.english_dataset['gender'] == 'male']
                ),
                'female_names': len(
                    self.english_dataset[self.english_dataset['gender'] == 'female']
                ),
            },
            'cache_size': len(self._cache),
            'default_threshold': self.default_threshold,
        }
    
    def clear_cache(self):

        self._cache.clear()

