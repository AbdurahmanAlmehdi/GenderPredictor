

from typing import List, Tuple, Optional
from rapidfuzz import process, fuzz
import pandas as pd


def find_best_match(
    name: str,
    dataset_names: List[str],
    scorer=fuzz.token_sort_ratio,
    score_cutoff: float = 0.0
) -> Optional[Tuple[str, float, int]]:

    if not name or not dataset_names:
        return None
    
    result = process.extractOne(
        name,
        dataset_names,
        scorer=scorer,
        score_cutoff=score_cutoff
    )
    
    return result


def find_top_matches(
    name: str,
    dataset_names: List[str],
    limit: int = 5,
    scorer=fuzz.token_sort_ratio,
    score_cutoff: float = 0.0
) -> List[Tuple[str, float, int]]:

    if not name or not dataset_names:
        return []
    
    results = process.extract(
        name,
        dataset_names,
        scorer=scorer,
        limit=limit,
        score_cutoff=score_cutoff
    )
    
    return results


def match_name_in_dataframe(
    name: str,
    df: pd.DataFrame,
    name_column: str = 'name',
    threshold: float = 70.0
) -> Optional[pd.Series]:

    if df.empty or name_column not in df.columns:
        return None
    
    names_list = df[name_column].tolist()
    match = find_best_match(name, names_list)
    
    if not match or match[1] < threshold:
        return None
    
    matched_name = match[0]
    matched_row = df.loc[df[name_column] == matched_name].iloc[0]
    
    return matched_row


def calculate_confidence(
    similarity_score: float,
    frequency: Optional[int] = None,
    max_frequency: Optional[int] = None
) -> float:

    if frequency is None or max_frequency is None or max_frequency == 0:
        return similarity_score
    

    frequency_score = (frequency / max_frequency) * 100
    

    confidence = (similarity_score * 0.7) + (frequency_score * 0.3)
    
    return min(confidence, 100.0)


def get_scorer_by_name(scorer_name: str):

    scorers = {
        'ratio': fuzz.ratio,
        'token_sort': fuzz.token_sort_ratio,
        'token_set': fuzz.token_set_ratio,
        'partial': fuzz.partial_ratio,
        'partial_token_sort': fuzz.partial_token_sort_ratio,
    }
    
    scorer = scorers.get(scorer_name.lower())
    if scorer is None:
        raise ValueError(
            f'Invalid scorer name: {scorer_name}. '
            f'Available scorers: {list(scorers.keys())}'
        )
    
    return scorer

