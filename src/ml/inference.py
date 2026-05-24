import pandas as pd
import redis
import json
import pickle
import sys
import warnings

warnings.filterwarnings('ignore') 

def run_inference():
    print("Loading ML Model into memory...")
    try:
        with open("models/lgbm_model.pkl", "rb") as f:
            model = pickle.load(f)
    except FileNotFoundError:
        print("Model not found! Did you run train.py?")
        sys.exit(1)

    print("Connecting to Redis...")
    r = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)

    print("🎧 Listening for live pitches... (Press Ctrl+C to stop)")
    print("-" * 50)

    while True:
        result = r.brpop("live_pitches", timeout=0)
        
        if result:
            queue_name, pitch_json = result
            pitch_data = json.loads(pitch_json)

            df_pitch = pd.DataFrame([pitch_data])
            features = ['launch_speed', 'launch_angle', 'hc_x', 'hc_y', 'game_year', 'home_team']
            X = df_pitch[features].copy()
            X['home_team'] = X['home_team'].astype('category')

            probability = model.predict_proba(X)[0][1]
            is_hr_text = "💥 HOME RUN!" if probability > 0.5 else "Routine Play"
            
            payload = {
                "velo": float(X['launch_speed'].values[0]),
                "angle": float(X['launch_angle'].values[0]),
                "stadium": str(X['home_team'].values[0]),
                "probability": float(probability),
                "result_text": is_hr_text
            }
            
            print(f"⚾ Processed: {payload['velo']} mph at {payload['angle']}° -> {payload['result_text']}")
            
            r.publish("predictions_channel", json.dumps(payload))

if __name__ == "__main__":
    run_inference()