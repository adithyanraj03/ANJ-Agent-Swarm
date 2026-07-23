from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List
import json
import asyncio
import os
import glob
from pathlib import Path

ws_router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        # We need a copy of the list because elements might be removed during iteration
        for connection in list(self.active_connections):
            try:
                await connection.send_text(json.dumps(message))
            except Exception:
                self.disconnect(connection)

manager = ConnectionManager()

async def tail_latest_log():
    """Background task to tail the most recent JSONL log file and broadcast events."""
    log_dir = os.path.expanduser("~/.anj_swarm/logs")
    os.makedirs(log_dir, exist_ok=True)
    
    current_file = None
    f = None
    
    while True:
        try:
            # Find the most recently modified .jsonl file
            list_of_files = glob.glob(f"{log_dir}/*.jsonl")
            if not list_of_files:
                await asyncio.sleep(2)
                continue
                
            latest_file = max(list_of_files, key=os.path.getmtime)
            
            # If a new session started, switch files
            if current_file != latest_file:
                if f:
                    f.close()
                current_file = latest_file
                f = open(current_file, "r")
                if current_file is not None:
                    # It's a completely new session that just started
                    f.seek(0)
                else:
                    # Dashboard just started up, don't replay the old finished session
                    f.seek(0, os.SEEK_END)
                
            # Try reading a new line
            line = f.readline()
            if not line:
                await asyncio.sleep(0.5)
                continue
                
            # Broadcast the event
            try:
                event_data = json.loads(line)
                await manager.broadcast(event_data)
            except json.JSONDecodeError:
                pass
                
        except Exception as e:
            print(f"Error in tail_latest_log: {e}")
            await asyncio.sleep(2)


@ws_router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # On connection, instantly replay the current active session
        log_dir = os.path.expanduser("~/.anj_swarm/logs")
        list_of_files = glob.glob(f"{log_dir}/*.jsonl")
        if list_of_files:
            latest_file = max(list_of_files, key=os.path.getmtime)
            with open(latest_file, "r") as f:
                for line in f:
                    try:
                        event_data = json.loads(line)
                        await websocket.send_text(json.dumps(event_data))
                    except json.JSONDecodeError:
                        pass

        while True:
            data = await websocket.receive_text()
            # Handle incoming client messages if any
    except WebSocketDisconnect:
        manager.disconnect(websocket)
