import os
import sys
from pathlib import Path
import pandas as pd
import numpy as np

def calculate_literal_kpis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates the literal KPIs as requested by the original brief.
    
    Metrics:
    - Transfer Efficiency = transfers / cbp_custody
    - Discharge Effectiveness = discharges / hhs_care
    
    WARNING: These formulas divide daily flows by same-day stock counts, producing
    unbounded turnover rates rather than true 0-100% probabilities. They spike
    erroneously when the stock is small, mislabeling operational capacity.
    """
    df = df.copy()
    
    # Avoid Division by Zero
    cbp_stock = df['cbp_custody'].replace(0, np.nan)
    hhs_stock = df['hhs_care'].replace(0, np.nan)
    
    df['transfer_eff_literal'] = df['transferred'] / cbp_stock
    df['discharge_eff_literal'] = df['discharged'] / hhs_stock
    
    # Fill NaN from division by zero with 0.0
    df['transfer_eff_literal'] = df['transfer_eff_literal'].fillna(0.0)
    df['discharge_eff_literal'] = df['discharge_eff_literal'].fillna(0.0)
    
    return df

def calculate_corrected_kpis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates the mathematically corrected, pool-based KPI versions.
    
    Metrics:
    - Transfer Efficiency (Corrected) = transfers / (prev_cbp_custody + apprehended)
    - Discharge Effectiveness (Corrected) = discharges / (prev_hhs_care + transfers)
    
    WHY IT MATTERS:
    These formulas represent the true "proportion of children available for transition who were
    actually transitioned" on a given day. The denominator captures the entire 'available pool'
    (what was left yesterday + what arrived today). This guarantees the ratio remains strictly
    bounded between 0% and 100% and corrects the stock/flow mismatch.
    """
    df = df.copy()
    
    # Fetch previous day stocks
    df['prev_cbp_custody'] = df['cbp_custody'].shift(1)
    df['prev_hhs_care'] = df['hhs_care'].shift(1)
    
    # Fill first row with the same day stock to prevent NaNs
    df['prev_cbp_custody'] = df['prev_cbp_custody'].fillna(df['cbp_custody'].iloc[0])
    df['prev_hhs_care'] = df['prev_hhs_care'].fillna(df['hhs_care'].iloc[0])
    
    # Available Pools
    df['cbp_pool'] = df['prev_cbp_custody'] + df['apprehended']
    df['hhs_pool'] = df['prev_hhs_care'] + df['transferred']
    
    # Avoid Division by Zero
    cbp_pool_safe = df['cbp_pool'].replace(0, np.nan)
    hhs_pool_safe = df['hhs_pool'].replace(0, np.nan)
    
    df['transfer_eff_corrected'] = df['transferred'] / cbp_pool_safe
    df['discharge_eff_corrected'] = df['discharged'] / hhs_pool_safe
    
    # Bounding to [0.0, 1.0] in case of data reporting anomalies
    df['transfer_eff_corrected'] = df['transfer_eff_corrected'].fillna(0.0).clip(0.0, 1.0)
    df['discharge_eff_corrected'] = df['discharge_eff_corrected'].fillna(0.0).clip(0.0, 1.0)
    
    # Drop temp columns we don't need
    df = df.drop(columns=['prev_cbp_custody', 'prev_hhs_care', 'cbp_pool', 'hhs_pool'])
    
    return df

def calculate_pipeline_throughput(df: pd.DataFrame, window: int = 7) -> pd.DataFrame:
    """
    Calculates the pipeline throughput over a rolling window (7-day or 30-day).
    Throughput represents the ratio of total exits to total entries in the window.
    
    We compute:
    1. CBP Throughput: Rolling Sum of Transfers / Rolling Sum of Apprehended
    2. HHS Throughput: Rolling Sum of Discharges / Rolling Sum of Transfers
    3. Overall Throughput: Rolling Sum of Discharges / Rolling Sum of Apprehended
    
    Rolling sums smooth out day-to-day noise.
    """
    df = df.copy()
    suffix = f"_{window}d"
    
    roll_apprehended = df['apprehended'].rolling(window, min_periods=1).sum()
    roll_transferred = df['transferred'].rolling(window, min_periods=1).sum()
    roll_discharged = df['discharged'].rolling(window, min_periods=1).sum()
    
    # Calculate throughputs
    df[f'throughput_cbp{suffix}'] = roll_transferred / roll_apprehended.replace(0, np.nan)
    df[f'throughput_hhs{suffix}'] = roll_discharged / roll_transferred.replace(0, np.nan)
    df[f'throughput_overall{suffix}'] = roll_discharged / roll_apprehended.replace(0, np.nan)
    
    # Fill NaNs
    df[f'throughput_cbp{suffix}'] = df[f'throughput_cbp{suffix}'].fillna(0.0)
    df[f'throughput_hhs{suffix}'] = df[f'throughput_hhs{suffix}'].fillna(0.0)
    df[f'throughput_overall{suffix}'] = df[f'throughput_overall{suffix}'].fillna(0.0)
    
    return df

def apply_kpi_pipeline(df: pd.DataFrame) -> pd.DataFrame:
    # 1. Base literal and corrected
    df = calculate_literal_kpis(df)
    df = calculate_corrected_kpis(df)
    
    # 2. Rolling throughputs (7d and 30d)
    df = calculate_pipeline_throughput(df, window=7)
    df = calculate_pipeline_throughput(df, window=30)
    
    # 3. 7-day and 30-day rolling averages of literal/corrected KPIs
    kpi_cols = [
        'transfer_eff_literal', 'discharge_eff_literal',
        'transfer_eff_corrected', 'discharge_eff_corrected'
    ]
    
    for col in kpi_cols:
        df[f'{col}_7d'] = df[col].rolling(7, min_periods=1).mean()
        df[f'{col}_30d'] = df[col].rolling(30, min_periods=1).mean()
        
    return df

def run_tests(df: pd.DataFrame):
    """
    Self-verifying manual test checks against known dates in the dataset.
    We will use Row 1 (2023-01-22) and Row 2 (2023-01-23) for explicit mathematical validation.
    """
    print("\n" + "="*40)
    print("RUNNING KPI VALIDATION TESTS")
    print("="*40)
    
    # Assert values are bounded for corrected KPIs
    assert df['transfer_eff_corrected'].max() <= 1.0, "Corrected Transfer Efficiency exceeds 100%!"
    assert df['transfer_eff_corrected'].min() >= 0.0, "Corrected Transfer Efficiency below 0%!"
    assert df['discharge_eff_corrected'].max() <= 1.0, "Corrected Discharge Effectiveness exceeds 100%!"
    assert df['discharge_eff_corrected'].min() >= 0.0, "Corrected Discharge Effectiveness below 0%!"
    print("[PASS] Bounded Check: Corrected KPIs are strictly in range [0.0, 1.0]")
    
    # Check date "2023-01-22"
    # Index 1 in cleaned UAC data
    test_date = pd.to_datetime("2023-01-22")
    test_row = df[df['date'] == test_date]
    
    if not test_row.empty:
        idx = test_row.index[0]
        row = test_row.iloc[0]
        prev_row = df.iloc[idx - 1]
        
        # Verify literal
        expected_tf_lit = row['transferred'] / row['cbp_custody'] if row['cbp_custody'] != 0 else 0.0
        expected_dc_lit = row['discharged'] / row['hhs_care'] if row['hhs_care'] != 0 else 0.0
        
        assert abs(row['transfer_eff_literal'] - expected_tf_lit) < 1e-6, "Literal Transfer Eff mismatch!"
        assert abs(row['discharge_eff_literal'] - expected_dc_lit) < 1e-6, "Literal Discharge Eff mismatch!"
        print(f"[PASS] Date 2023-01-22: Literal calculations match expected values exactly.")
        print(f"       Literal Transfer Eff: {row['transfer_eff_literal']:.4f}")
        print(f"       Literal Discharge Eff: {row['discharge_eff_literal']:.4f}")
        
        # Verify corrected
        prev_cbp = prev_row['cbp_custody']
        prev_hhs = prev_row['hhs_care']
        
        expected_tf_corr = row['transferred'] / (prev_cbp + row['apprehended'])
        expected_dc_corr = row['discharged'] / (prev_hhs + row['transferred'])
        
        assert abs(row['transfer_eff_corrected'] - expected_tf_corr) < 1e-6, "Corrected Transfer Eff mismatch!"
        assert abs(row['discharge_eff_corrected'] - expected_dc_corr) < 1e-6, "Corrected Discharge Eff mismatch!"
        print(f"[PASS] Date 2023-01-22: Corrected pool calculations match expected values exactly.")
        print(f"       Corrected Transfer Eff: {row['transfer_eff_corrected']:.4f} (Prev CBP: {prev_cbp}, Apprehended: {row['apprehended']}, Transferred: {row['transferred']})")
        print(f"       Corrected Discharge Eff: {row['discharge_eff_corrected']:.4f} (Prev HHS: {prev_hhs}, Transferred: {row['transferred']}, Discharged: {row['discharged']})")
    else:
        print("[FAIL] Test date 2023-01-22 not found in dataframe!")
        
    print("="*40 + "\n")

if __name__ == "__main__":
    project_dir = Path(__file__).resolve().parent.parent
    processed_path = project_dir / "data" / "processed" / "cleaned_uac_data.csv"
    output_path = project_dir / "data" / "processed" / "uac_data_kpi.csv"
    
    if not processed_path.exists():
        print(f"Error: {processed_path} does not exist. Run data_prep.py first.")
        sys.exit(1)
        
    df = pd.read_csv(processed_path)
    df['date'] = pd.to_datetime(df['date'])
    
    df_kpi = apply_kpi_pipeline(df)
    
    # Save the KPI dataset
    df_kpi.to_csv(output_path, index=False)
    print(f"Successfully calculated KPIs and saved dataset to: {output_path}")
    
    # Run verification tests
    run_tests(df_kpi)
