import asyncio
import websockets
import json

async def test_matchmaking():
    # We are mocking the JWT token requirement for this quick test
    uri = "ws://127.0.0.1:8000/ws/matchmaking?token=mock_token_for_now"
    
    async with websockets.connect(uri) as websocket:
        print("Connected to Gateway!")
        
        while True:
            response = await websocket.recv()
            data = json.loads(response)
            print(f"Received: {data}")
            
            if data.get("event") == "MATCH_FOUND":
                break

asyncio.run(test_matchmaking())
