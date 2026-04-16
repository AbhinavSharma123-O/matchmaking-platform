"use client";

import { useState, useRef } from "react";

export default function Home() {
  const [status, setStatus] = useState<"idle" | "searching" | "found">("idle");
  const [matchDetails, setMatchDetails] = useState<any>(null);
  const ws = useRef<WebSocket | null>(null);

  const startMatchmaking = () => {
    setStatus("searching");

    // Connect directly to your local FastAPI Gateway
    ws.current = new WebSocket("ws://127.0.0.1:8000/ws/matchmaking?token=mock_token_for_now");

    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      console.log("Incoming Event:", data);

      if (data.event === "QUEUED") {
        setStatus("searching");
      } else if (data.event === "MATCH_FOUND") {
        setStatus("found");
        setMatchDetails(data);
        ws.current?.close(); // Cleanly close connection once matched
      }
    };

    ws.current.onclose = () => {
      console.log("WebSocket disconnected.");
    };

    ws.current.onerror = (error) => {
      console.error("WebSocket error:", error);
      setStatus("idle");
      alert("Failed to connect to the Matchmaking Gateway. Is Uvicorn running?");
    };
  };

  const resetLobby = () => {
    setStatus("idle");
    setMatchDetails(null);
  };

  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-zinc-950 text-white font-sans">
      <div className="w-full max-w-md p-8 bg-zinc-900 border border-zinc-800 rounded-xl shadow-2xl flex flex-col items-center">
        
        <h1 className="text-2xl font-bold mb-8 tracking-wide">RANKED LOBBY</h1>

        {status === "idle" && (
          <button 
            onClick={startMatchmaking}
            className="w-full py-4 bg-emerald-600 hover:bg-emerald-500 text-white font-bold rounded shadow-lg shadow-emerald-900/50 transition-all active:scale-95"
          >
            FIND MATCH
          </button>
        )}

        {status === "searching" && (
          <div className="flex flex-col items-center animate-pulse">
            <div className="w-12 h-12 border-4 border-emerald-500 border-t-transparent rounded-full animate-spin mb-4"></div>
            <p className="text-zinc-400 font-medium tracking-widest text-sm uppercase">Searching for players...</p>
          </div>
        )}

        {status === "found" && matchDetails && (
          <div className="w-full flex flex-col items-center animate-in fade-in zoom-in duration-300">
            <div className="w-16 h-16 bg-emerald-500 rounded-full flex items-center justify-center mb-4 shadow-[0_0_30px_rgba(16,185,129,0.5)]">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" strokeWidth="3" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7"></path></svg>
            </div>
            <h2 className="text-xl font-bold text-emerald-400 mb-6 tracking-wide">MATCH FOUND</h2>
            
            <div className="w-full bg-zinc-950 p-4 rounded border border-zinc-800 mb-6 w-full text-sm">
              <div className="flex justify-between mb-2">
                <span className="text-zinc-500">Match ID</span>
                <span className="font-mono text-zinc-300">{matchDetails.match_id}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-zinc-500">Game Server</span>
                <span className="font-mono text-emerald-500">{matchDetails.server_ip}</span>
              </div>
            </div>

            <button 
              onClick={resetLobby}
              className="w-full py-3 bg-zinc-800 hover:bg-zinc-700 text-zinc-300 font-medium rounded transition-colors"
            >
              Return to Lobby
            </button>
          </div>
        )}

      </div>
    </main>
  );
}