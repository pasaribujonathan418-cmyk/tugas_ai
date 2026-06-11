import pandas as pd
import numpy as np
from io import StringIO

def detect_csv_separator(content):
    """
    Auto-detect CSV separator (comma or semicolon).

    Args:
        content: Raw CSV content as string

    Returns:
        Detected separator: ',' or ';'
    """
    lines = content.split('\n')[:5]
    comma_count = sum(line.count(',') for line in lines)
    semicolon_count = sum(line.count(';') for line in lines)

    return ';' if semicolon_count > comma_count else ','

def normalize_column_names(df):
    """
    Normalize column names: strip whitespace and convert to lowercase.

    Args:
        df: Input DataFrame

    Returns:
        DataFrame with normalized column names
    """
    df.columns = df.columns.str.strip().str.lower()
    return df

def normalize_gender(value):
    """
    Normalize gender values to 'M' or 'F'.

    Accepts: L/P, l/p, Laki-laki/Perempuan, male/female, M/F, m/f

    Args:
        value: Gender value as string

    Returns:
        Normalized gender: 'M' or 'F'

    Raises:
        ValueError: If value cannot be normalized
    """
    if pd.isna(value):
        raise ValueError("Gender value is missing")

    value_str = str(value).strip().lower()

    if value_str in ['l', 'laki-laki', 'male', 'm']:
        return 'M'
    elif value_str in ['p', 'perempuan', 'female', 'f']:
        return 'F'
    else:
        raise ValueError(f"Invalid gender value: {value}")

def validate_and_preprocess_csv(file_content):
    """
    Validate and preprocess uploaded CSV file.

    Required columns: nama_balita, umur_bulan, jenis_kelamin, tinggi_cm, berat_kg, kecamatan
    Optional columns: wilayah

    Args:
        file_content: Raw CSV content as string

    Returns:
        Tuple of (DataFrame, list of error messages)
        If errors exist, DataFrame will be None

    Raises:
        ValueError: For critical parsing errors
    """
    errors = []

    try:
        separator = detect_csv_separator(file_content)
        df = pd.read_csv(StringIO(file_content), sep=separator)
    except Exception as e:
        raise ValueError(f"Failed to parse CSV: {str(e)}")

    if df.empty:
        raise ValueError("CSV file is empty")

    df = normalize_column_names(df)

    required_columns = ['nama_balita', 'umur_bulan', 'jenis_kelamin', 'tinggi_cm', 'berat_kg', 'kecamatan']
    missing_columns = [col for col in required_columns if col not in df.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")

    df_clean = df.copy()

    try:
        df_clean['umur_bulan'] = pd.to_numeric(df_clean['umur_bulan'], errors='coerce')
    except Exception as e:
        errors.append(f"Error converting umur_bulan to numeric: {str(e)}")

    try:
        df_clean['tinggi_cm'] = pd.to_numeric(df_clean['tinggi_cm'], errors='coerce')
    except Exception as e:
        errors.append(f"Error converting tinggi_cm to numeric: {str(e)}")

    try:
        df_clean['berat_kg'] = pd.to_numeric(df_clean['berat_kg'], errors='coerce')
    except Exception as e:
        errors.append(f"Error converting berat_kg to numeric: {str(e)}")

    invalid_rows = []

    for idx, row in df_clean.iterrows():
        row_errors = []

        if pd.isna(row['umur_bulan']):
            row_errors.append(f"Row {idx + 2}: umur_bulan is not numeric")
        elif not (0 <= row['umur_bulan'] <= 60):
            row_errors.append(f"Row {idx + 2}: umur_bulan must be between 0 and 60 months")

        if pd.isna(row['tinggi_cm']):
            row_errors.append(f"Row {idx + 2}: tinggi_cm is not numeric")
        elif not (30 <= row['tinggi_cm'] <= 150):
            row_errors.append(f"Row {idx + 2}: tinggi_cm must be between 30 and 150 cm")

        if pd.isna(row['berat_kg']):
            row_errors.append(f"Row {idx + 2}: berat_kg is not numeric")
        elif not (2 <= row['berat_kg'] <= 50):
            row_errors.append(f"Row {idx + 2}: berat_kg must be between 2 and 50 kg")

        try:
            normalize_gender(row['jenis_kelamin'])
        except ValueError as e:
            row_errors.append(f"Row {idx + 2}: {str(e)}")

        if row_errors:
            invalid_rows.extend(row_errors)

    if invalid_rows:
        errors.extend(invalid_rows)

    df_clean = df_clean.dropna(subset=['umur_bulan', 'tinggi_cm', 'berat_kg'])

    df_clean['jenis_kelamin'] = df_clean['jenis_kelamin'].apply(normalize_gender)

    df_clean['bmi'] = df_clean['berat_kg'] / (df_clean['tinggi_cm'] / 100) ** 2

    physiologically_impossible = df_clean[
        (df_clean['bmi'] < 6) | (df_clean['bmi'] > 40)
    ].index.tolist()

    if physiologically_impossible:
        df_clean = df_clean.drop(physiologically_impossible)
        errors.append(f"Removed {len(physiologically_impossible)} rows with physiologically impossible BMI values")

    return df_clean, errors

def prepare_features_for_prediction(df):
    """
    Prepare features for model prediction.

    Computes BMI and encodes categorical variables.

    Formula for BMI:
    BMI = berat_kg / (tinggi_cm / 100)^2

    Args:
        df: Preprocessed DataFrame

    Returns:
        DataFrame with features ready for prediction
    """
    X = df[['umur_bulan', 'jenis_kelamin', 'tinggi_cm', 'berat_kg', 'bmi']].copy()

    X['jenis_kelamin'] = (X['jenis_kelamin'] == 'M').astype(int)

    return X
