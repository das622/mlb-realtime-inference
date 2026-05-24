import pandas as pd
import redis
import json
import time
import sys

def simulate_stream():
    print("Connecting to Redis...")
    # Because we are running inside Docker, the host is simply 'redis'
    try:
        r = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)
        r.ping() # Quick test to make sure it connects
    except redis.ConnectionError:
        print("Could not connect to Redis. Is the container running?")
        sys.exit(1)

    print("Loading historical pitches...")
    # We use the clean data we generated in train.py
    try:
        df = pd.read_csv("data/processed/clean_statcast.csv")
    except FileNotFoundError:
        print("Could not find the clean data. Did you run train.py first?")
        sys.exit(1)

    print(f"Loaded {len(df)} pitches. Starting live broadcast! (Press Ctrl+C to stop)")
    print("-" * 50)
    
    # Loop through the dataframe one row at a time
    for index, row in df.iterrows():
        # Convert the row data into a Python dictionary
        pitch_data = row.to_dict()
        
        # Convert the dictionary into a JSON string (which is how data travels over the web)
        pitch_json = json.dumps(pitch_data)
        
        # Push the JSON string into a Redis list called "live_pitches"
        # lpush means "Left Push" - inserting it at the front of the line
        r.lpush("live_pitches", pitch_json)
        
        # Print a nice message to our terminal so we can watch it happen
        print(f"⚾ Pitch {index + 1}: {pitch_data['launch_speed']} mph at {pitch_data['launch_angle']} deg in {pitch_data['home_team']}")
        
        # Pause for 3 seconds to mimic the time between real pitches
        time.sleep(3)

if __name__ == "__main__":
    simulate_stream()