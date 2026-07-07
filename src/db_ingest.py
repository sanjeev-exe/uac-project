import pandas as pd
import sqlite3
from pathlib import Path

def setup_db():
    base_dir = Path(__file__).resolve().parent.parent
    csv_path = base_dir / "data" / "processed" / "uac_data_kpi.csv"
    db_path = base_dir / "data" / "processed" / "uac_database.db"
    
    if not csv_path.exists():
        print(f"Error: {csv_path} does not exist.")
        return
        
    print(f"Reading data from {csv_path}...")
    df = pd.read_csv(csv_path)
    
    print(f"Connecting to SQLite database at {db_path}...")
    conn = sqlite3.connect(db_path)
    
    print("Writing data to 'kpi_data' table...")
    df.to_sql("kpi_data", conn, if_exists="replace", index=False)
    
    # Create indexes for faster queries
    conn.execute("CREATE INDEX IF NOT EXISTS idx_date ON kpi_data(date)")
    
    conn.close()
    print(f"Successfully loaded {len(df)} rows into {db_path}")

if __name__ == "__main__":
    setup_db()
