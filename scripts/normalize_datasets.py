
import sys
import pandas as pd
import argparse
from pathlib import Path


def normalize_gender(gender_value):

    if pd.isna(gender_value):
        return None
    
    gender_str = str(gender_value).strip().lower()
    
 
    gender_map = {
        'm': 'male',
        'male': 'male',
        'man': 'male',
        'boy': 'male',
        '1': 'male',
        'f': 'female',
        'female': 'female',
        'woman': 'female',
        'girl': 'female',
        '0': 'female',
    }
    
    return gender_map.get(gender_str)


def normalize_arabic_format1(input_file):

    print(f'Processing Arabic format 1: {input_file}')
    
    try:

        df = None
        for delimiter in [',', '\t', '|']:
            try:
                df = pd.read_csv(input_file, delimiter=delimiter)
                if len(df.columns) >= 3:
                    break
            except:
                continue
        
        if df is None:
            raise ValueError('Could not read file with any common delimiter')
        
        print(f'Loaded {len(df)} rows, columns: {list(df.columns)}')
        

        columns = {col.lower(): col for col in df.columns}
        
 
        arabic_col = None
        for key in ['arabic_name', 'arabic', 'name_arabic', 'arabic name']:
            if key in columns:
                arabic_col = columns[key]
                break
        
        if not arabic_col:
            first_col = df.columns[0]
            if any(ord(char) >= 0x0600 and ord(char) <= 0x06FF for char in str(df[first_col].iloc[0])):
                arabic_col = first_col
            else:

                arabic_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]
        

        gender_col = None
        for key in ['gender', 'sex', 'g']:
            if key in columns:
                gender_col = columns[key]
                break
        
        if not gender_col:

            for col in df.columns:
                unique_vals = df[col].dropna().unique()
                if any(str(v).lower() in ['m', 'f', 'male', 'female'] for v in unique_vals):
                    gender_col = col
                    break
        
        if not arabic_col or not gender_col:
            raise ValueError(f'Could not identify required columns. Found: {list(df.columns)}')
        

        result_df = pd.DataFrame()
        result_df['name'] = df[arabic_col]
        result_df['gender'] = df[gender_col].apply(normalize_gender)
        result_df['frequency'] = 1000
        
 
        result_df = result_df.dropna(subset=['name', 'gender'])
        result_df = result_df[result_df['name'].str.strip() != '']
        
        print(f'Normalized {len(result_df)} valid Arabic names')
        return result_df
        
    except Exception as e:
        print(f'Error processing Arabic format 1: {e}')
        return None


def normalize_arabic_format2(input_file):

    print(f'Processing Arabic format 2: {input_file}')
    
    try:

        df = None
        for delimiter in [',', '\t', '|']:
            try:
                df = pd.read_csv(input_file, delimiter=delimiter)
                if len(df.columns) >= 2:
                    break
            except:
                continue
        
        if df is None:
            raise ValueError('Could not read file with any common delimiter')
        
        print(f'Loaded {len(df)} rows, columns: {list(df.columns)}')
        

        name_col = df.columns[0]
        gender_col = df.columns[1] if len(df.columns) > 1 else None
        
        if not gender_col:
            raise ValueError('Gender column not found')
        

        result_df = pd.DataFrame()
        result_df['name'] = df[name_col]
        result_df['gender'] = df[gender_col].apply(normalize_gender)
        result_df['frequency'] = 1000

        result_df = result_df.dropna(subset=['name', 'gender'])
        result_df = result_df[result_df['name'].str.strip() != '']
        
        print(f'Normalized {len(result_df)} valid Arabic names')
        return result_df
        
    except Exception as e:
        print(f'Error processing Arabic format 2: {e}')
        return None


def normalize_english_format1(input_file):

    print(f'Processing English format 1: {input_file}')
    
    try:

        df = pd.read_csv(input_file, sep='\t', header=None)
        
        print(f'Loaded {len(df)} rows, columns: {df.shape[1]}')

        if df.shape[1] >= 3:
            df.columns = ['name', 'indicator1', 'indicator2']
        elif df.shape[1] == 2:
            df.columns = ['name', 'indicator1']
        else:
            raise ValueError('Insufficient columns')
        

        result_df = pd.DataFrame()
        result_df['name'] = df['name']
        

        if 'indicator1' in df.columns:
            result_df['gender'] = df['indicator1'].apply(
                lambda x: 'male' if str(x).strip() == '1' else 'female'
            )
        
        result_df['frequency'] = 1000 
        

        result_df = result_df.dropna(subset=['name', 'gender'])
        result_df = result_df[result_df['name'].str.strip() != '']
        
        print(f'Normalized {len(result_df)} valid English names')
        return result_df
        
    except Exception as e:
        print(f'Error processing English format 1: {e}')
        return None


def normalize_english_format2(input_file):
    print(f'Processing English format 2: {input_file}')
    
    try:
        df = pd.read_csv(input_file)
        
        print(f'Loaded {len(df)} rows, columns: {list(df.columns)}')
        

        columns = {col.lower().strip(): col for col in df.columns}
        
        name_col = None
        gender_col = None
        count_col = None
        

        for key in ['name', 'names']:
            if key in columns:
                name_col = columns[key]
                break
        

        for key in ['gender', 'sex', 'g']:
            if key in columns:
                gender_col = columns[key]
                break
        

        for key in ['count', 'frequency', 'freq', 'total']:
            if key in columns:
                count_col = columns[key]
                break
        
        if not name_col or not gender_col:
            raise ValueError(f'Required columns not found. Available: {list(df.columns)}')
        

        result_df = pd.DataFrame()
        result_df['name'] = df[name_col]
        result_df['gender'] = df[gender_col].apply(normalize_gender)
        

        if count_col:
            result_df['frequency'] = df[count_col].fillna(1000)
        else:
            result_df['frequency'] = 1000
        

        result_df = result_df.dropna(subset=['name', 'gender'])
        result_df = result_df[result_df['name'].str.strip() != '']
        
        print(f'Normalized {len(result_df)} valid English names')
        return result_df
        
    except Exception as e:
        print(f'Error processing English format 2: {e}')
        return None


def auto_detect_format(input_file):

    print(f'\n{"="*60}')
    print(f'Auto-detecting format for: {input_file}')
    print(f'{"="*60}\n')
    

    try:

        df_preview = pd.read_csv(input_file, nrows=5)
        columns = [col.lower().strip() for col in df_preview.columns]
        
        print(f'Detected columns: {columns}')
        

        if 'name' in columns and 'gender' in columns:
            if 'count' in columns or 'frequency' in columns:
                return normalize_english_format2(input_file)
            else:

                first_name = str(df_preview.iloc[0][df_preview.columns[0]])
                if any(ord(char) >= 0x0600 and ord(char) <= 0x06FF for char in first_name):
                    return normalize_arabic_format2(input_file)
                else:
                    return normalize_english_format2(input_file)
        

        if 'arabic_name' in columns or 'arabic name' in columns:
            return normalize_arabic_format1(input_file)
        

        first_col_sample = str(df_preview.iloc[0][df_preview.columns[0]])
        if any(ord(char) >= 0x0600 and ord(char) <= 0x06FF for char in first_col_sample):
            return normalize_arabic_format2(input_file)
        

        if len(df_preview.columns) <= 3:
            return normalize_english_format1(input_file)
        

        return normalize_english_format2(input_file)
        
    except Exception as e:
        print(f'Error in auto-detection: {e}')
        

        try:
            df_preview = pd.read_csv(input_file, sep='\t', nrows=5, header=None)
            return normalize_english_format1(input_file)
        except:
            pass
    
    print('❌ Could not auto-detect format')
    return None


def merge_and_deduplicate(dataframes):

    if not dataframes:
        return None
    

    merged_df = pd.concat(dataframes, ignore_index=True)
    
    print(f'\nTotal rows before deduplication: {len(merged_df)}')
    

    merged_df = merged_df.sort_values('frequency', ascending=False)
    

    merged_df = merged_df.drop_duplicates(subset=['name'], keep='first')
    

    merged_df = merged_df.sort_values('name')
    
    print(f'Total rows after deduplication: {len(merged_df)}')
    
    return merged_df


def main():

    parser = argparse.ArgumentParser(
        description='Normalize various name datasets into standard format'
    )
    parser.add_argument(
        'input_files',
        nargs='+',
        help='Input CSV files to normalize'
    )
    parser.add_argument(
        '--output',
        '-o',
        required=True,
        help='Output file path'
    )
    parser.add_argument(
        '--language',
        '-l',
        choices=['arabic', 'english', 'auto'],
        default='auto',
        help='Language of the dataset (default: auto-detect)'
    )
    
    args = parser.parse_args()
    
    print('='*60)
    print('Dataset Normalization Tool')
    print('='*60)
    
    all_dataframes = []
    

    for input_file in args.input_files:
        if not Path(input_file).exists():
            print(f'\n❌ File not found: {input_file}')
            continue
        
        result_df = auto_detect_format(input_file)
        
        if result_df is not None and not result_df.empty:
            all_dataframes.append(result_df)
            print(f'✓ Successfully processed: {input_file}')
        else:
            print(f'❌ Failed to process: {input_file}')
    

    if all_dataframes:
        print(f'\n{"="*60}')
        print('Merging and deduplicating datasets...')
        print(f'{"="*60}')
        
        final_df = merge_and_deduplicate(all_dataframes)
        
        if final_df is not None:

            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            

            final_df.to_csv(args.output, index=False)
            
            print(f'\n{"="*60}')
            print('✅ SUCCESS!')
            print(f'{"="*60}')
            print(f'Output file: {args.output}')
            print(f'Total names: {len(final_df)}')
            print(f'Male names: {len(final_df[final_df["gender"] == "male"])}')
            print(f'Female names: {len(final_df[final_df["gender"] == "female"])}')
            

            print(f'\nSample data:')
            print(final_df.head(10).to_string(index=False))
            
            return 0
        else:
            print('\n❌ Failed to merge datasets')
            return 1
    else:
        print('\n❌ No datasets were successfully processed')
        return 1


if __name__ == '__main__':
    sys.exit(main())

