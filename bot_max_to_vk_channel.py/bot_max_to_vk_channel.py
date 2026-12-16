import os
import time
import requests
import urllib3
urllib3.disable_warnings()

MAX_TOKEN = os.getenv("MAX_BOT_TOKEN")
VK_TOKEN = os.getenv("VK_TOKEN")
VK_PEER = os.getenv("VK_CHANNEL_PEER_ID")
MAX_CHAT = os.getenv("MAX_SOURCE_CHAT_ID")

print("NEW BOT MAX->VK_CHANNEL started", flush=True)
print("WATCH CHAT:", MAX_CHAT, flush=True)

seen = set()
first_run = True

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
        r = requests.get(
            "https://platform-api2.max.ru/messages",
            params={"chat_id": MAX_CHAT, "count": 5},
            headers={"Authorization": f"Bearer {MAX_TOKEN}"},
            timeout=20,
            verify=False
        )
        print("HISTORY STATUS:", r.status_code, r.text[:600], flush=True)
        data = r.json()
        msgs = data.get("messages") or data.get("data") or []

        if msgs and first_run:
            last = msgs[-1]
            text = get_text(last)
            print("FIRST RUN - SEND LAST:", text[:100], flush=True)
            if text:
                send_vk(text)
            for m in msgs:
                mid = m.get("mid") or m.get("id") or m.get("message_id")
                if mid:
                    seen.add(mid)
            first_run = False
        else:
            for m in reversed(msgs):
                mid = m.get("mid") or m.get("id") or m.get("message_id")
                text = get_text(m)
                if not text or mid in seen:
                    continue
                seen.add(mid)
                print("NEW FROM HISTORY:", text[:100], flush=True)
                send_vk(text)
    except Exception as e:
        print("error: MAX connection failed, retry", flush=True)
    time.sleep(15)