import pandas as pd
import numpy as np
import os

def load_data_balita(filepath=r"C:\Users\LENOVO\Downloads\Project AI V1\data_balita.csv"):
    """
    Load the main balita dataset.

    Args:
        filepath: Path to data_balita.csv

    Returns:
        DataFrame with columns: umur_bulan, jenis_kelamin, tinggi_cm, status_gizi
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Dataset not found at {filepath}")

    df = pd.read_csv(filepath)
    df.columns = df.columns.str.strip().str.lower()

    print(f"Loaded {len(df)} records from data_balita.csv")
    print(f"Columns: {list(df.columns)}")
    print(f"\nFirst few rows:")
    print(df.head())
    print(f"\nData types:")
    print(df.dtypes)
    print(f"\nStatus Gizi distribution:")
    print(df.get('status gizi', df.get('status_gizi', pd.Series())).value_counts())

    return df

def load_data_provinsi(filepath=r"C:\Users\LENOVO\Downloads\Project AI V1\data_balita provinsi.csv"):
    """
    Load the provincial-level balita dataset.

    Args:
        filepath: Path to data_balita provinsi.csv

    Returns:
        DataFrame with provincial statistics
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Dataset not found at {filepath}")

    df = pd.read_csv(filepath, skiprows=4)
    print(f"Loaded provincial data with {len(df)} records")
    print(f"Columns: {list(df.columns)}")
    print(f"\nFirst few rows:")
    print(df.head())

    return df

if __name__ == "__main__":
    print("=== LOADING DATA_BALITA ===\n")
    df_balita = load_data_balita()

    print("\n\n=== LOADING DATA_BALITA PROVINSI ===\n")
    df_provinsi = load_data_provinsi()
