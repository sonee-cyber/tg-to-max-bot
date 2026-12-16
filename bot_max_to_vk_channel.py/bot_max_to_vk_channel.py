import os
import time
import requests

MAX_TOKEN = os.getenv("MAX_BOT_TOKEN")
VK_TOKEN = os.getenv("VK_TOKEN")
VK_PEER = os.getenv("VK_CHANNEL_PEER_ID")
MAX_CHAT = os.getenv("MAX_SOURCE_CHAT_ID")

print("NEW BOT MAX->VK_CHANNEL started", flush=True)
print("WATCH CHAT:", MAX_CHAT, flush=True)

offset = 0

while True:
    try:
        r = requests.get(
            "https://platform-api.max.ru/v1/bots/updates",
            params={"access_token": MAX_TOKEN, "offset": offset, "timeout": 30},
            timeout=40
        )
        data = r.json()
        updates = data.get("updates", [])
        for u in updates:
            offset = u.get("update_id", offset) + 1
            msg = u.get("message", {})
            print("UPDATE:", u, flush=True)
            chat_id = msg.get("chat_id")
            body = msg.get("body") or {}
            text = msg.get("text") or body.get("text") or ""
            if str(chat_id) != str(MAX_CHAT):
                print("SKIP OTHER CHAT:", chat_id, flush=True)
                continue
            if not text:
                print("SKIP NO TEXT", flush=True)
                continue
            print("Got from MAX:", text[:100], flush=True)
            vk = requests.post(
                "https://api.vk.com/method/wall.post",
                data={
                    "owner_id": int(VK_PEER),
                    "from_group": 1,
                    "message": text,
                    "access_token": VK_TOKEN,
                    "v": "5.199"
                },
                timeout=20
            )
            print("VK post:", vk.text[:200], flush=True)
    except Exception as e:
        print("error:", e, flush=True)
        time.sleep(5)