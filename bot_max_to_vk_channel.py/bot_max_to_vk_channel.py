import os
import time
import requests
import urllib3
import random
urllib3.disable_warnings()

MAX_TOKEN = os.getenv("MAX_BOT_TOKEN")
VK_TOKEN = os.getenv("VK_TOKEN")  # <-- СЮДА ТОКЕН СООБЩЕСТВА, а не личный!
VK_PEER = int(os.getenv("VK_CHANNEL_PEER_ID"))  # -235897666
MAX_CHAT = os.getenv("MAX_SOURCE_CHAT_ID")

print("NEW BOT MAX->VK_CHANNEL started", flush=True)
print("WATCH CHAT:", MAX_CHAT, flush=True)
print("VK CHANNEL:", VK_PEER, flush=True)

seen = set()
first_run = True

def get_mid(msg):
    body = msg.get("body") or {}
    return body.get("mid") or msg.get("mid") or msg.get("id")

def get_text(msg):
    body = msg.get("body") or {}
    return body.get("text") or msg.get("text") or ""

def send_vk_channel(text):
    vk = requests.post(
        "https://api.vk.com/method/messages.send",
        data={
            "peer_id": VK_PEER,
            "random_id": random.randint(1, 2147483647),
            "message": text,
            "access_token": VK_TOKEN,
            "v": "5.199"
        },
        timeout=20
    )
    print("VK channel post:", vk.text[:400], flush=True)

while True:
    try:
        r = requests.get(
            "https://platform-api2.max.ru/messages",
            params={"chat_id": MAX_CHAT, "count": 5},
            headers={"Authorization": MAX_TOKEN},
            timeout=20,
            verify=False
        )
        print("HISTORY STATUS:", r.status_code, flush=True)
        data = r.json()
        msgs = data.get("messages") or data.get("data") or []

        if msgs and first_run:
            last = msgs[0]
            text = get_text(last)
            print("FIRST RUN - SEND LAST:", text[:100], flush=True)
            if text:
                send_vk_channel(text)
            for m in msgs:
                mid = get_mid(m)
                if mid:
                    seen.add(mid)
            first_run = False
        else:
            for m in reversed(msgs):
                mid = get_mid(m)
                text = get_text(m)
                if not text or mid in seen:
                    continue
                seen.add(mid)
                print("NEW FROM HISTORY:", text[:100], flush=True)
                send_vk_channel(text)
    except Exception as e:
        print("error:", e, flush=True)
    time.sleep(15)