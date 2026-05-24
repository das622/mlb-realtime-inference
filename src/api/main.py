from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse
from redis.asyncio import Redis
import json
import asyncio

app = FastAPI(title="MLB Real-Time Inference API")

# A sleek, built-in dashboard to visualize our WebSocket stream
html_dashboard = """
<!DOCTYPE html>
<html>
    <head>
        <title>MLB Live ML Predictions</title>
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; background-color: #121212; color: #ffffff; padding: 40px; display: flex; flex-direction: column; align-items: center; }
            .card { background-color: #1e1e1e; border-radius: 12px; padding: 30px; margin-bottom: 20px; width: 400px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); border-left: 5px solid #007bff; }
            .hr-card { border-left: 5px solid #ff4757; }
            h2 { margin-top: 0; font-size: 1.2rem; color: #888; }
            .metric { font-size: 2rem; font-weight: bold; margin: 10px 0; }
            .stadium { font-size: 1rem; color: #aaa; text-transform: uppercase; letter-spacing: 1px; }
            .prob { font-size: 1.5rem; color: #00d2d3; margin-top: 15px; border-top: 1px solid #333; padding-top: 15px; }
            .prob-hr { color: #ff4757; }
        </style>
    </head>
    <body>
        <h1 style="margin-bottom: 40px;">⚾ Live Inference Stream</h1>
        <div id="stream-container">
            <div style="color: #666; text-align: center;">Waiting for pitches...</div>
        </div>
        <script>
            // Connect to our FastAPI WebSocket
            var ws = new WebSocket("ws://localhost:8000/ws");
            
            ws.onmessage = function(event) {
                var data = JSON.parse(event.data);
                var container = document.getElementById('stream-container');
                
                // Remove the "Waiting" text on the first pitch
                if (container.innerHTML.includes("Waiting")) { container.innerHTML = ""; }
                
                // Determine styling based on if it's a home run
                var isHR = data.probability > 0.5;
                var cardClass = isHR ? "card hr-card" : "card";
                var probClass = isHR ? "prob prob-hr" : "prob";
                
                // Create the new pitch card
                var card = document.createElement('div');
                card.className = cardClass;
                card.innerHTML = `
                    <h2>PITCH DETECTED</h2>
                    <div class="metric">${data.velo} MPH <span style="color:#555">|</span> ${data.angle}°</div>
                    <div class="stadium">📍 ${data.stadium}</div>
                    <div class="${probClass}">
                        ${data.result_text} ( ${(data.probability * 100).toFixed(1)}% )
                    </div>
                `;
                
                // Add to top of the list and keep only the last 3 visible
                container.prepend(card);
                if (container.children.length > 3) {
                    container.removeChild(container.lastChild);
                }
            };
        </script>
    </body>
</html>
"""

@app.get("/")
async def get_dashboard():
    # When you visit localhost:8000, serve the HTML code above
    return HTMLResponse(html_dashboard)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    # Connect to Redis using asyncio so we don't block the web server
    r = Redis(host='redis', port=6379, db=0, decode_responses=True)
    pubsub = r.pubsub()
    
    # Listen to the exact channel our inference script is publishing to
    await pubsub.subscribe("predictions_channel")
    
    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                # Instantly forward the JSON prediction to the connected browser
                await websocket.send_text(message["data"])
    except Exception as e:
        print(f"WebSocket closed: {e}")
    finally:
        await pubsub.unsubscribe("predictions_channel")
        await r.aclose()