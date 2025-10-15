

import sys
import pandas as pd
from pathlib import Path


def validate_dataset(file_path: str, language: str) -> bool:

    print(f'\n{"="*60}')
    print(f'Validating {language} dataset: {file_path}')
    print(f'{"="*60}')
    

    if not Path(file_path).exists():
        print(f'❌ ERROR: File not found at {file_path}')
        return False
    
    try:

        df = pd.read_csv(file_path)
        print(f'✓ File loaded successfully')
        

        required_columns = ['name', 'gender']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f'❌ ERROR: Missing required columns: {missing_columns}')
            print(f'   Found columns: {list(df.columns)}')
            return False
        
        print(f'✓ Required columns present: {required_columns}')
        

        if 'frequency' in df.columns:
            print(f'✓ Optional frequency column found')
        else:
            print(f'⚠ WARNING: No frequency column (will use equal weights)')
        

        if df['name'].isna().any():
            empty_count = df['name'].isna().sum()
            print(f'⚠ WARNING: {empty_count} empty names found')
        

        unique_genders = df['gender'].unique()
        print(f'✓ Gender values found: {list(unique_genders)}')
        
        valid_genders = ['male', 'female', 'm', 'f']
        invalid_genders = [g for g in unique_genders if g not in valid_genders]
        if invalid_genders:
            print(f'⚠ WARNING: Unexpected gender values: {invalid_genders}')
        

        print(f'\n📊 Dataset Statistics:')
        print(f'   Total names: {len(df)}')
        print(f'   Unique names: {df["name"].nunique()}')
        print(f'   Male names: {len(df[df["gender"].isin(["male", "m"])])}')
        print(f'   Female names: {len(df[df["gender"].isin(["female", "f"])])}')
        
        if 'frequency' in df.columns:
            print(f'   Total frequency: {df["frequency"].sum()}')
            print(f'   Average frequency: {df["frequency"].mean():.2f}')
        
        print(f'\n✅ {language} dataset is valid!')
        return True
        
    except Exception as e:
        print(f'❌ ERROR: Failed to validate dataset: {e}')
        return False


def main():

    print('\n🔍 Gender Predictor Dataset Validator')
    print('='*60)
    

    arabic_path = 'datasets/arabic_names.csv'
    english_path = 'datasets/english_names.csv'
    

    arabic_valid = validate_dataset(arabic_path, 'Arabic')
    english_valid = validate_dataset(english_path, 'English')
    

    print(f'\n{"="*60}')
    print('📋 VALIDATION SUMMARY')
    print(f'{"="*60}')
    print(f'Arabic dataset: {"✅ VALID" if arabic_valid else "❌ INVALID"}')
    print(f'English dataset: {"✅ VALID" if english_valid else "❌ INVALID"}')
    
    if arabic_valid and english_valid:
        print('\n🎉 All datasets are valid! You can now start the API.')
        print('   Run: uvicorn app.main:app --reload')
        return 0
    else:
        print('\n⚠ Please fix the errors above before starting the API.')
        return 1


if __name__ == '__main__':
    sys.exit(main())

