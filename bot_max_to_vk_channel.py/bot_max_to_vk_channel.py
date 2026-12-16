import os
import time
import requests

MAX_TOKEN = os.getenv("MAX_BOT_TOKEN")
VK_TOKEN = os.getenv("VK_TOKEN")
VK_PEER = os.getenv("VK_CHANNEL_PEER_ID")
MAX_CHAT = os.getenv("MAX_SOURCE_CHAT_ID")

print("NEW BOT MAX->VK_CHANNEL started", flush=True)
print("WATCH CHAT:", MAX_CHAT, flush=True)

seen = set()

def get_text(msg):
    body = msg.get("body") or {}
    return msg.get("text") or body.get("text") or ""

def send_vk(text):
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
    print("VK post:", vk.text[:300], flush=True)

while True:
    try:
        # 1. Пробуем историю канала напрямую
        r = requests.get(
            f"https://platform-api.max.ru/v1/bots/chats/{MAX_CHAT}/messages",
            params={"access_token": MAX_TOKEN, "count": 5},
            timeout=20
        )
        print("HISTORY STATUS:", r.status_code, r.text[:500], flush=True)
        data = r.json()
        msgs = data.get("messages") or data.get("data") or []
        for m in reversed(msgs):
            mid = m.get("mid") or m.get("id") or m.get("message_id")
            text = get_text(m)
            if not text or mid in seen:
                continue
            seen.add(mid)
            print("NEW FROM HISTORY:", text[:100], flush=True)
            send_vk(text)
    except Exception as e:
        print("error:", e, flush=True)
    time.sleep(15)