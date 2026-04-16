import json
import asyncio
from datetime import datetime, timezone
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query, status
import redis.asyncio as aioredis

REDIS_URL = "redis://redis:6379"

app = FastAPI(title="Matchmaking API Gateway")
redis_client = aioredis.from_url(REDIS_URL, decode_responses=True)

@app.websocket("/ws/matchmaking")
async def matchmaking_endpoint(websocket: WebSocket, token: str = Query(...)):
    
    # --- PHASE 1 MOCK AUTH ---
    user_payload = {
        "sub": "test_player_1",
        "region": "ap-south-1",
        "rank": 1500
    }
    # -------------------------

    await websocket.accept()
    user_id = user_payload["sub"]
    region = user_payload.get("region", "ap-south-1")
    
    queue_key = f"queue:{region}:ranked"
    player_data = {
        "user_id": user_id,
        "rank": user_payload.get("rank", 1500),
        "home_region": region,
        "status": "searching",
        "joined_at": int(datetime.now(timezone.utc).timestamp())
    }
    
    try:
        async with redis_client.pipeline(transaction=True) as pipe:
            await pipe.hset(f"player:{user_id}", mapping=player_data)
            await pipe.zadd(queue_key, {user_id: player_data["joined_at"]})
            await pipe.execute()
            
        await websocket.send_json({"event": "QUEUED", "message": "Searching for match..."})
        
        pubsub = redis_client.pubsub()
        await pubsub.subscribe(f"user:{user_id}")
        
        async for message in pubsub.listen():
            if message["type"] == "message":
                data = json.loads(message["data"])
                await websocket.send_json(data)
                
                if data.get("event") == "MATCH_FOUND":
                    break
                    
    except WebSocketDisconnect:
        pass 
    finally:
        async with redis_client.pipeline(transaction=True) as pipe:
            await pipe.zrem(queue_key, user_id)
            await pipe.delete(f"player:{user_id}")
            await pipe.execute()
        if hasattr(pubsub, 'unsubscribe'):
            await pubsub.unsubscribe(f"user:{user_id}")
