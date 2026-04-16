# Event-Driven Matchmaking Architecture

A full-stack, distributed matchmaking system built to handle highly concurrent player queues, inspired by modern competitive gaming architectures. 

This project demonstrates the ability to decouple synchronous web traffic from heavy backend processing using an event-driven microservices architecture, in-memory queues, and atomic database transactions.

## 🏗 Architecture Overview

The system consists of three completely containerized microservices communicating across an isolated Docker network:

1. **The Gateway (FastAPI):** A high-throughput WebSocket server. It accepts player connections, holds the persistent socket open, and rapidly writes player state to the Redis queue.
2. **The Worker (Python/Asyncio):** A decoupled background engine. It constantly monitors the Redis queue, pairs players, and executes the matchmaking logic.
3. **The Frontend (Next.js/React):** A responsive UI that interfaces directly with the WebSocket gateway for real-time, no-reload state updates.

### The Transactional Outbox Pattern
To prevent "split-brain" scenarios where a match is pushed to a client but fails to save in the database, this system utilizes the **Transactional Outbox Pattern**. 

When the Worker forms a match, it executes a single, atomic PostgreSQL transaction that simultaneously writes the match record AND the outgoing notification event. Only after the database safely commits this transaction does the Worker publish the success payload to the Redis Pub/Sub bus to be routed back to the client.

## 🚀 Tech Stack
* **Backend:** Python, FastAPI, Asyncpg
* **Frontend:** TypeScript, Next.js, React, Tailwind CSS
* **Database:** PostgreSQL (Relational persistence)
* **Message Broker / Queue:** Redis (In-memory queue & Pub/Sub event bus)
* **DevOps:** Docker, Docker Compose

## 🛠 Quickstart (Local Development)

Because the entire architecture is fully containerized, you do not need Python, Node, or Postgres installed on your local machine.

**1. Clone the repository**
```bash
git clone [https://github.com/YOUR_USERNAME/matchmaking-platform.git](https://github.com/YOUR_USERNAME/matchmaking-platform.git)
2. Boot the cluster

Bash
docker-compose up --build -d
3. Access the application

Open your browser and navigate to: http://localhost:3000

Click "Find Match" to trigger the distributed flow.

4. View live service logs

Bash
docker-compose logs -f
5. Tear down the cluster

Bash
docker-compose down

Commit that file to your repo:
```cmd
git add README.md
git commit -m "docs: Add architectural README"
cd matchmaking-platform
