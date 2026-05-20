import asyncio
import json
import os
import time
import requests
import websockets

TOKEN = os.getenv("DISCORD_TOKEN")

STATUS = "dnd"
CUSTOM_STATUS = "haha lol so funny"
USE_EMOJI = True

if not TOKEN:
    print("DISCORD_TOKEN environment variable not found!")
    exit()

headers = {
    "Authorization": TOKEN
}

r = requests.get(
    "https://discord.com/api/v10/users/@me",
    headers=headers
)

if r.status_code != 200:
    print("Invalid token!")
    exit()

user = r.json()
print(f"Logged in as {user['username']} ({user['id']})!")

activity = {
    "name": "Custom Status",
    "type": 4,
    "state": CUSTOM_STATUS,
    "id": "custom"
}

if USE_EMOJI:
    activity["emoji"] = {
        "name": "rose",
        "id": "1506723221699952760",
        "animated": True
    }


async def discord_gateway():
    uri = "wss://gateway.discord.gg/?v=10&encoding=json"

    async with websockets.connect(uri) as ws:
        hello = json.loads(await ws.recv())
        heartbeat_interval = hello["d"]["heartbeat_interval"]

        async def heartbeat():
            while True:
                await asyncio.sleep(heartbeat_interval / 1000)
                await ws.send(json.dumps({
                    "op": 1,
                    "d": None
                }))

        asyncio.create_task(heartbeat())

        identify = {
            "op": 2,
            "d": {
                "token": TOKEN,
                "properties": {
                    "$os": "linux",
                    "$browser": "chrome",
                    "$device": "render"
                },
                "presence": {
                    "status": STATUS,
                    "afk": False,
                    "activities": [activity]
                }
            }
        }

        await ws.send(json.dumps(identify))

        while True:
            msg = await ws.recv()
            data = json.loads(msg)

            if data.get("op") == 11:
                print("Heartbeat acknowledged")


while True:
    try:
        asyncio.run(discord_gateway())
    except Exception as e:
        print("Connection lost, reconnecting...", e)

    time.sleep(5)