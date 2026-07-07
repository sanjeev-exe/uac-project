import os
import sys
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from statsmodels.tsa.seasonal import STL

# Set style for visual excellence
sns.set_theme(style="whitegrid")
plt.rcParams.update({
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 14,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'figure.titlesize': 16,
    'figure.dpi': 150
})

def resample_to_daily(df):
    """
    Resamples data to a strict daily frequency to support STL decomposition.
    Stock variables are forward filled.
    Flow variables are distributed evenly over the days elapsed since the last report.
    """
    df_temp = df.copy().set_index('date')
    full_range = pd.date_range(start=df_temp.index.min(), end=df_temp.index.max(), freq='D')
    df_daily = df_temp.reindex(full_range)
    
    # Stock variables: forward fill
    df_daily['cbp_custody'] = df_daily['cbp_custody'].ffill()
    df_daily['hhs_care'] = df_daily['hhs_care'].ffill()
    
    # Backfill days_elapsed to know the denominator for distribution
    df_daily['days_elapsed_backfill'] = df_temp['days_elapsed'].reindex(full_range).bfill()
    
    # Flow variables: divide total flow by days elapsed, then backfill to distribute evenly
    for col in ['apprehended', 'transferred', 'discharged']:
        raw_flow = df_temp[col].reindex(full_range)
        # We calculate the daily rate at the report date, and backfill it over the elapsed days
        daily_rate = raw_flow / df_daily['days_elapsed_backfill']
        df_daily[col] = daily_rate.bfill()
        
    df_daily = df_daily.reset_index().rename(columns={'index': 'date'})
    
    # Recompute derived date fields
    df_daily['weekday'] = df_daily['date'].dt.dayofweek
    df_daily['is_weekend'] = df_daily['weekday'].isin([5, 6]).astype(int)
    df_daily['month'] = df_daily['date'].dt.month
    df_daily['year'] = df_daily['date'].dt.year
    
    return df_daily

def detect_backlog_windows(df, window=14):
    """
    Algorithm to detect sustained backlog windows (14+ days) where:
    1. HHS Care stock is increasing over a 14-day window.
    2. Discharge effectiveness (corrected) is below the historical median,
       indicating exits are failing to keep pace with stock.
    """
    # Calculate corrected discharge effectiveness
    prev_hhs = df['hhs_care'].shift(1).fillna(df['hhs_care'].iloc[0])
    df['discharge_eff'] = df['discharged'] / (prev_hhs + df['transferred']).replace(0, 1)
    
    # Rolling change in hhs_care
    df['hhs_change_14'] = df['hhs_care'].diff(window)
    
    # Rolling average of discharge effectiveness
    df['discharge_eff_roll_14'] = df['discharge_eff'].rolling(window).mean()
    
    # Historical median
    hist_median = df['discharge_eff'].median()
    
    # Base backlog flag
    df['backlog_flag'] = (df['hhs_change_14'] > 0) & (df['discharge_eff_roll_14'] < hist_median)
    
    # Find contiguous blocks of backlog_flag == True that are at least 14 days long
    backlog_windows = []
    in_window = False
    start_idx = None
    
    for i, flag in enumerate(df['backlog_flag']):
        if flag and not in_window:
            in_window = True
            start_idx = i
        elif not flag and in_window:
            in_window = False
            duration = i - start_idx
            if duration >= window:
                backlog_windows.append((df['date'].iloc[start_idx], df['date'].iloc[i - 1]))
            start_idx = None
            
    # Check if a window is active at the end
    if in_window:
        duration = len(df) - start_idx
        if duration >= window:
            backlog_windows.append((df['date'].iloc[start_idx], df['date'].iloc[-1]))
            
    return backlog_windows, df

def run_analysis(data_path: Path, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load processed data
    df = pd.read_csv(data_path)
    df['date'] = pd.to_datetime(df['date'])
    
    print(f"Loaded {len(df)} rows of cleaned data.")
    
    # Define Regimes (based on HHS Care stock levels)
    # R1: Surge (2023-08-01 to 2024-01-31)
    # R2: Equilibrium (2024-02-01 to 2024-12-31)
    # R3: Low-Volume (2025-01-01 to 2025-12-21)
    r1_start, r1_end = pd.to_datetime('2023-08-01'), pd.to_datetime('2024-01-31')
    r2_start, r2_end = pd.to_datetime('2024-02-01'), pd.to_datetime('2024-12-31')
    r3_start, r3_end = pd.to_datetime('2025-01-01'), pd.to_datetime('2025-12-21')
    
    # ----------------------------------------------------
    # 1. Stock Time Series Plot
    # ----------------------------------------------------
    fig, ax1 = plt.subplots(figsize=(12, 6))
    
    color = '#1f77b4'
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Children in HHS Care', color=color)
    ax1.plot(df['date'], df['hhs_care'], color=color, linewidth=2, label='HHS Care')
    ax1.tick_params(axis='y', labelcolor=color)
    
    ax2 = ax1.twinx()
    color = '#ff7f0e'
    ax2.set_ylabel('Children in CBP Custody', color=color)
    ax2.plot(df['date'], df['cbp_custody'], color=color, linewidth=1.5, alpha=0.8, label='CBP Custody')
    ax2.tick_params(axis='y', labelcolor=color)
    
    # Shade regimes
    ax1.axvspan(df['date'].min(), r1_start, color='gray', alpha=0.08, label='Pre-Surge')
    ax1.axvspan(r1_start, r1_end, color='red', alpha=0.08, label='2023 Surge')
    ax1.axvspan(r2_start, r2_end, color='blue', alpha=0.05, label='2024 Equilibrium')
    ax1.axvspan(r3_start, df['date'].max(), color='green', alpha=0.08, label='2025 Low-Volume')
    
    plt.title('UAC System Stock Variables and Operational Regimes')
    fig.tight_layout()
    plt.savefig(output_dir / 'stock_time_series.png', dpi=300)
    plt.close()
    
    # ----------------------------------------------------
    # 2. Flow Time Series Plot
    # ----------------------------------------------------
    plt.figure(figsize=(12, 6))
    plt.plot(df['date'], df['apprehended'], color='#d62728', alpha=0.6, label='Apprehended (CBP Entries)')
    plt.plot(df['date'], df['transferred'], color='#9467bd', alpha=0.7, label='Transferred (CBP to HHS)')
    plt.plot(df['date'], df['discharged'], color='#2ca02c', alpha=0.6, label='Discharged (HHS Exits)')
    plt.xlabel('Date')
    plt.ylabel('Daily Child Flow Counts')
    plt.title('Daily Flow Volumes Across Care Transition Stages')
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / 'flow_time_series.png', dpi=300)
    plt.close()
    
    # ----------------------------------------------------
    # 3. Discharge Distribution & Anomalies
    # ----------------------------------------------------
    plt.figure(figsize=(10, 5))
    sns.histplot(df['discharged'], kde=True, color='#2ca02c', bins=40)
    
    zero_days = df[df['discharged'] == 0]
    zero_pct = (len(zero_days) / len(df)) * 100
    
    plt.axvline(0, color='red', linestyle='--', linewidth=1.5, label=f'Zero-Discharge Days ({len(zero_days)} days, {zero_pct:.1f}%)')
    plt.xlabel('Daily Discharged Count')
    plt.ylabel('Frequency')
    plt.title('Distribution of Daily HHS Discharges & Anomalies')
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / 'discharge_distribution.png', dpi=300)
    plt.close()
    
    print(f"Zero-Discharge Days detected: {len(zero_days)} out of {len(df)} days ({zero_pct:.1f}%).")
    
    # ----------------------------------------------------
    # 4. Correlation Heatmap
    # ----------------------------------------------------
    plt.figure(figsize=(8, 6))
    corr_cols = ['apprehended', 'cbp_custody', 'transferred', 'hhs_care', 'discharged']
    corr_matrix = df[corr_cols].corr()
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", linewidths=.5, vmin=-1, vmax=1)
    plt.title('Correlation Matrix of Stock and Flow Variables')
    plt.tight_layout()
    plt.savefig(output_dir / 'correlation_heatmap.png', dpi=300)
    plt.close()
    
    # ----------------------------------------------------
    # 5. Weekday vs Weekend Comparison & Hypothesis Testing
    # ----------------------------------------------------
    # Group by weekday and compare means
    # Recall: 0=Monday, 6=Sunday. Weekend is [5, 6].
    weekday_means = df.groupby('is_weekend')[['transferred', 'discharged']].mean()
    print("\nMean Flows: Weekday vs Weekend")
    print(weekday_means)
    
    # Hypothesis test: Do transfers/discharges slow on weekends?
    # Weekdays vs Weekends
    transfers_wd = df[df['is_weekend'] == 0]['transferred']
    transfers_we = df[df['is_weekend'] == 1]['transferred']
    
    discharges_wd = df[df['is_weekend'] == 0]['discharged']
    discharges_we = df[df['is_weekend'] == 1]['discharged']
    
    # T-test for transfers
    t_stat_tr, p_val_tr = stats.ttest_ind(transfers_wd, transfers_we, equal_var=False)
    # T-test for discharges
    t_stat_dc, p_val_dc = stats.ttest_ind(discharges_wd, discharges_we, equal_var=False)
    
    print(f"\nWeekend Slowdown Hypothesis Testing (Welch's t-test):")
    print(f"Transfers: t-stat = {t_stat_tr:.3f}, p-value = {p_val_tr:.2e}")
    print(f"Discharges: t-stat = {t_stat_dc:.3f}, p-value = {p_val_dc:.2e}")
    
    # Save a comparison barplot
    df_melted = df.melt(id_vars=['is_weekend'], value_vars=['transferred', 'discharged'], 
                        var_name='Flow Type', value_name='Count')
    df_melted['Period'] = df_melted['is_weekend'].map({0: 'Weekday', 1: 'Weekend'})
    
    plt.figure(figsize=(8, 5))
    sns.barplot(data=df_melted, x='Flow Type', y='Count', hue='Period', palette='Set2', errorbar='ci')
    plt.title('Mean Operational Flows: Weekdays vs. Weekends')
    plt.ylabel('Average Child Flow Volume')
    plt.tight_layout()
    plt.savefig(output_dir / 'weekday_vs_weekend.png', dpi=300)
    plt.close()
    
    # ----------------------------------------------------
    # 6. Backlog Detection
    # ----------------------------------------------------
    backlog_windows, df_backlog = detect_backlog_windows(df)
    
    plt.figure(figsize=(12, 6))
    plt.plot(df_backlog['date'], df_backlog['hhs_care'], color='#1f77b4', linewidth=2, label='HHS Care Stock')
    
    # Shade backlog windows
    shaded_label = False
    for start, end in backlog_windows:
        label_text = 'Detected Backlog Period' if not shaded_label else None
        plt.axvspan(start, end, color='red', alpha=0.15, label=label_text)
        shaded_label = True
        
    plt.xlabel('Date')
    plt.ylabel('Children in HHS Care')
    plt.title('Sustained Backlog Windows (>14 Days of Accumulation and Depressed Exits)')
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / 'backlog_analysis.png', dpi=300)
    plt.close()
    
    print(f"\nSustained Backlog Windows (Total: {len(backlog_windows)}):")
    for start, end in backlog_windows:
        duration = (end - start).days + 1
        print(f"- {start.strftime('%Y-%m-%d')} to {end.strftime('%Y-%m-%d')} ({duration} days)")
        
    # ----------------------------------------------------
    # 7. Resampling for STL Decomposition and Trend Tests
    # ----------------------------------------------------
    df_daily = resample_to_daily(df)
    
    # Perform STL on hhs_care
    # We use a weekly seasonal cycle (period=7) because of the weekend slowdown
    stl = STL(df_daily['hhs_care'], period=7, robust=True)
    stl_result = stl.fit()
    
    fig, (ax1, ax2, ax3, ax4) = plt.subplots(4, 1, figsize=(12, 10), sharex=True)
    ax1.plot(df_daily['date'], stl_result.observed, color='black', label='Observed')
    ax1.set_title('STL Decomposition: HHS Care Stock')
    ax1.legend(loc='upper right')
    
    ax2.plot(df_daily['date'], stl_result.trend, color='blue', label='Trend')
    ax2.legend(loc='upper right')
    
    ax3.plot(df_daily['date'], stl_result.seasonal, color='green', label='Seasonal (7-day)')
    ax3.legend(loc='upper right')
    
    ax4.plot(df_daily['date'], stl_result.resid, color='red', label='Residual')
    ax4.legend(loc='upper right')
    
    plt.xlabel('Date')
    plt.tight_layout()
    plt.savefig(output_dir / 'stl_decomposition.png', dpi=300)
    plt.close()
    
    # Trend test on discharge rates
    # Let's check both literal and corrected discharge effectiveness
    prev_hhs_daily = df_daily['hhs_care'].shift(1).fillna(df_daily['hhs_care'].iloc[0])
    df_daily['discharge_rate_literal'] = df_daily['discharged'] / df_daily['hhs_care']
    df_daily['discharge_rate_corrected'] = df_daily['discharged'] / (prev_hhs_daily + df_daily['transferred'])
    
    # We'll run a linregress test against day index to evaluate "improving vs deteriorating"
    day_idx = np.arange(len(df_daily))
    
    # Literal version
    slope_lit, intercept_lit, r_val_lit, p_val_lit, std_err_lit = stats.linregress(day_idx, df_daily['discharge_rate_literal'])
    # Corrected version
    slope_corr, intercept_corr, r_val_corr, p_val_corr, std_err_corr = stats.linregress(day_idx, df_daily['discharge_rate_corrected'])
    
    print("\nDischarge Rate Trend Analysis (Linear Regression over time):")
    print(f"Literal Discharge Rate: slope = {slope_lit:.2e}/day, p-value = {p_val_lit:.2e}")
    if p_val_lit < 0.05:
        trend_lit = "improving (increasing)" if slope_lit > 0 else "deteriorating (decreasing)"
    else:
        trend_lit = "stable (no significant trend)"
    print(f"  -> Conclusion: The literal discharge rate is {trend_lit}.")
    
    print(f"Corrected Discharge Effectiveness: slope = {slope_corr:.2e}/day, p-value = {p_val_corr:.2e}")
    if p_val_corr < 0.05:
        trend_corr = "improving (increasing)" if slope_corr > 0 else "deteriorating (decreasing)"
    else:
        trend_corr = "stable (no significant trend)"
    print(f"  -> Conclusion: The corrected discharge effectiveness is {trend_corr}.")
    
    # Save the daily dataset to processed for easier modeling and visualization
    df_daily.to_csv(data_path.parent / 'cleaned_uac_data_daily.csv', index=False)
    print(f"\nSaved regular daily data to: {data_path.parent / 'cleaned_uac_data_daily.csv'}")

if __name__ == "__main__":
    project_dir = Path(__file__).resolve().parent.parent
    data_path = project_dir / "data" / "processed" / "cleaned_uac_data.csv"
    output_dir = project_dir / "outputs" / "figures"
    
    run_analysis(data_path, output_dir)
