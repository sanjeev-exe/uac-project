import os
import sys
from pathlib import Path
import pandas as pd
import numpy as np

def prep_data(raw_path: Path, processed_path: Path):
    print(f"Loading raw data from: {raw_path}")
    if not raw_path.exists():
        raise FileNotFoundError(f"Raw CSV not found at {raw_path}")
        
    # Read CSV, parse Date and use thousands=',' for numeric columns
    # Note: Column names have trailing/leading whitespaces and asterisks
    df = pd.read_csv(raw_path)
    
    # Strip column names
    df.columns = df.columns.str.strip()
    
    # Quirks fix 1: Drop trailing blank rows (rows that are all NaN)
    # The CSV has ~450 fully blank trailing rows
    initial_shape = df.shape
    df = df.dropna(how='all')
    print(f"Dropped blank rows: {initial_shape[0]} -> {df.shape[0]} rows")
    
    # Rename columns to clean snake_case
    rename_dict = {
        'Date': 'date',
        'Children apprehended and placed in CBP custody*': 'apprehended',
        'Children in CBP custody': 'cbp_custody',
        'Children transferred out of CBP custody': 'transferred',
        'Children in HHS Care': 'hhs_care',
        'Children discharged from HHS Care': 'discharged'
    }
    df = df.rename(columns=rename_dict)
    
    # Clean numeric columns (handling thousands comma-separated and other strings)
    num_cols = ['apprehended', 'cbp_custody', 'transferred', 'hhs_care', 'discharged']
    for col in num_cols:
        if col in df.columns:
            # Convert to string first to use str accessor
            df[col] = df[col].astype(str).str.replace(',', '').str.strip()
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Parse Date
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    
    # Check for unparseable dates
    null_dates = df['date'].isnull().sum()
    if null_dates > 0:
        print(f"Warning: {null_dates} dates could not be parsed and will be dropped.")
        df = df.dropna(subset=['date'])
        
    # Sort by date ascending to prepare for time series calculations
    df = df.sort_values('date').reset_index(drop=True)
    
    # Add derived columns:
    # 1. days_elapsed from Date.diff().dt.days. Fill first day with 1.0.
    df['days_elapsed'] = df['date'].diff().dt.days
    df['days_elapsed'] = df['days_elapsed'].fillna(1.0)
    
    # Verify days_elapsed is not 0 (which would cause DivisionByZero errors)
    df.loc[df['days_elapsed'] == 0, 'days_elapsed'] = 1.0
    
    # 2. net_cbp_change = apprehended - transferred
    df['net_cbp_change'] = df['apprehended'] - df['transferred']
    
    # 3. net_hhs_change = transferred - discharged
    df['net_hhs_change'] = df['transferred'] - df['discharged']
    
    # 4. weekday, is_weekend, month, year
    df['weekday'] = df['date'].dt.dayofweek  # 0=Monday, 6=Sunday
    df['is_weekend'] = df['weekday'].isin([5, 6]).astype(int)
    df['month'] = df['date'].dt.month
    df['year'] = df['date'].dt.year
    
    # Ensure processed directory exists
    processed_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Save cleaned output
    df.to_csv(processed_path, index=False)
    print(f"Saved cleaned data to: {processed_path}")
    
    # Print data quality summary
    print("\n" + "="*40)
    print("DATA QUALITY SUMMARY")
    print("="*40)
    print(f"Total Rows: {len(df)}")
    print(f"Date Range: {df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}")
    print(f"Null Values per Column:")
    print(df.isnull().sum())
    
    # Check for duplicate dates
    duplicate_dates = df['date'].duplicated().sum()
    print(f"Duplicate Date Count: {duplicate_dates}")
    if duplicate_dates > 0:
        print("Warning: Duplicate dates found!")
        print(df[df['date'].duplicated(keep=False)]['date'].value_counts())
        
    print(f"Mean days_elapsed: {df['days_elapsed'].mean():.2f}")
    print(f"Max days_elapsed: {df['days_elapsed'].max():.2f}")
    print(f"Min days_elapsed: {df['days_elapsed'].min():.2f}")
    print("="*40 + "\n")
    
    return df

if __name__ == "__main__":
    # Locate paths
    project_dir = Path(__file__).resolve().parent.parent
    raw_csv = project_dir / "data" / "raw" / "HHS_Unaccompanied_Alien_Children_Program.csv"
    processed_csv = project_dir / "data" / "processed" / "cleaned_uac_data.csv"
    
    prep_data(raw_csv, processed_csv)
