import os, time, requests

MAX_BOT_TOKEN = os.getenv("MAX_BOT_TOKEN", "")
VK_TOKEN = os.getenv("VK_TOKEN", "")
VK_CHANNEL_PEER_ID = int(os.getenv("VK_CHANNEL_PEER_ID", "-235897666"))
MAX_SOURCE_CHAT_ID = int(os.getenv("MAX_SOURCE_CHAT_ID", "-68522071113806"))

MAX_BASE = "https://botapi.max.ru"
VK_API = "https://api.vk.com/method"

print(f"NEW BOT MAX->VK_CHANNEL MAX_SRC={MAX_SOURCE_CHAT_ID} -> VK_CHANNEL={VK_CHANNEL_PEER_ID}", flush=True)

def vk_send(text, attachments=None):
    params = {
        "peer_id": VK_CHANNEL_PEER_ID,
        "message": text or "",
        "random_id": int(time.time()*1000) % (2**31),
        "access_token": VK_TOKEN,
        "v": "5.199",
    }
    if attachments:
        params["attachment"] = ",".join(attachments)
    r = requests.post(f"{VK_API}/messages.send", data=params, timeout=30)
    print("VK send:", r.status_code, r.text[:500], flush=True)
    return r.json()

def vk_upload_photo(image_url):
    try:
        r = requests.get(f"{VK_API}/photos.getMessagesUploadServer", params={"peer_id": VK_CHANNEL_PEER_ID, "access_token": VK_TOKEN, "v": "5.199"}, timeout=30).json()
        upload_url = r["response"]["upload_url"]
        img = requests.get(image_url, timeout=30).content
        up = requests.post(upload_url, files={"photo": ("photo.jpg", img)}, timeout=60).json()
        s = requests.get(f"{VK_API}/photos.saveMessagesPhoto", params={"photo": up["photo"], "server": up["server"], "hash": up["hash"], "access_token": VK_TOKEN, "v": "5.199"}, timeout=30).json()
        item = s["response"][0]
        return f"photo{item['owner_id']}_{item['id']}"
    except Exception as e:
        print("VK photo fail:", e, flush=True)
        return None

def max_get_updates(marker=None):
    params = {"access_token": MAX
