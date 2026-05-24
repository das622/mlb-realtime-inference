import pandas as pd
from pybaseball import statcast
import lightgbm as lgb
import pickle
import os

def fetch_data():
    print("Fetching data from Statcast...")
    df = statcast(start_dt="2023-04-01", end_dt="2023-04-07")
    return df

def preprocess_data(df):
    print(f"\nStarting rows: {len(df)}")
    
    df_clean = df[df['type'] == 'X'].copy()
    print(f"Batted balls only: {len(df_clean)}")
    
    df_clean['is_home_run'] = (df_clean['events'] == 'home_run').astype(int)
    
    features = ['launch_speed', 'launch_angle', 'hc_x', 'hc_y', 'game_year', 'home_team']
    columns_to_keep = features + ['is_home_run']
    
    df_clean = df_clean[columns_to_keep].dropna()
    print(f"Rows after dropping missing data: {len(df_clean)}")
    print(f"Total Home Runs in sample: {df_clean['is_home_run'].sum()}")
    
    return df_clean

def train_model(df):
    print("\nPreparing for LightGBM...")
    
    # STEP 1: The Categorical Magic
    # LightGBM is incredibly smart, but it needs us to explicitly tell Pandas 
    # that 'home_team' is a category, not just a random string of text.
    df['home_team'] = df['home_team'].astype('category')
    
    # STEP 2: Separate Features (X) and Target (y)
    features = ['launch_speed', 'launch_angle', 'hc_x', 'hc_y', 'game_year', 'home_team']
    X = df[features]
    y = df['is_home_run']
    
    print("Training model...")
    # STEP 3: Instantiate and Train
    # class_weight='balanced' automatically fixes the 236 vs 4405 imbalance!
    model = lgb.LGBMClassifier(
        class_weight='balanced', 
        random_state=42,
        n_estimators=100
    )
    
    model.fit(X, y)
    print("Training complete!")
    
    return model

def save_model(model):
    print("\nSaving model artifact...")
    
    os.makedirs("models", exist_ok=True)
    
    with open("models/lgbm_model.pkl", "wb") as f:
        pickle.dump(model, f)
        
    print("Success! Model saved to models/lgbm_model.pkl")

if __name__ == "__main__":
    # 1. Get the data
    raw_df = fetch_data()
    
    # 2. Clean the data
    clean_df = preprocess_data(raw_df)
    clean_df.to_csv("data/processed/clean_statcast.csv", index=False)
    
    # 3. Train the model
    trained_model = train_model(clean_df)
    
    # 4. Save the model to disk
    save_model(trained_model)