import asyncio
import json
import time
import logging
import redis.asyncio as aioredis

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
REDIS_URL = "redis://redis:6379"

class MatchmakingWorker:
    def __init__(self):
        self.redis = aioredis.from_url(REDIS_URL, decode_responses=True)

    async def run(self):
        import asyncpg
        logging.info("Matchmaking Worker started. Connecting to DB...")
        
        # Connect to Postgres
        db_pool = await asyncpg.create_pool(
            user='admin', password='secretpassword', 
            database='matchmaking', host='postgres'
        )
        queue_key = "queue:ap-south-1:ranked"

        try:
            while True:
                players = await self.redis.zrange(queue_key, 0, 0) 

                if players:
                    user_id = players[0]
                    match_id = f"match_IND_{int(time.time())}"
                    channel = f"user:{user_id}"
                    
                    event_payload = {
                        "event": "MATCH_FOUND", 
                        "match_id": match_id,
                        "server_ip": "104.21.4.15"
                    }

                    # THE TRANSACTIONAL OUTBOX PATTERN
                    async with db_pool.acquire() as conn:
                        async with conn.transaction():
                            # 1. Write the Match
                            await conn.execute(
                                "INSERT INTO matches (match_id) VALUES ($1)", 
                                match_id
                            )
                            # 2. Write the Player Mapping
                            await conn.execute(
                                "INSERT INTO match_players (match_id, user_id) VALUES ($1, $2)", 
                                match_id, user_id
                            )
                            # 3. Write the Outbox Event (Guaranteed atomicity)
                            await conn.execute(
                                "INSERT INTO outbox_events (aggregate_id, event_type, payload) VALUES ($1, $2, $3)", 
                                match_id, "MATCH_CREATED", json.dumps(event_payload)
                            )
                            
                    logging.info(f"Match {match_id} safely committed to database.")

                    # Only AFTER successful DB commit do we remove from queue and notify
                    async with self.redis.pipeline(transaction=True) as pipe:
                        await pipe.zrem(queue_key, user_id)
                        await pipe.publish(channel, json.dumps(event_payload))
                        await pipe.execute()

                await asyncio.sleep(1) 
                
        except asyncio.CancelledError:
            logging.info("Worker shutting down.")
        finally:
            await db_pool.close()
            await self.redis.close()

if __name__ == "__main__":
    worker = MatchmakingWorker()
    try:
        asyncio.run(worker.run())
    except KeyboardInterrupt:
        pass
