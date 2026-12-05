
import json, sys, time, uuid
import requests

URL = "https://android.chat.openai.com/backend-api/f/conversation"
MODEL = "gpt-6-Luna"

MESSAGE = "write a lil poem about a fat kid and senpai anime hoe."

def main():
    print(f"[>] sending: {MESSAGE!r} ({len(MESSAGE)} chars)", flush=True)
    headers = {"User-Agent": "ChatGPT/1.2024.000 (Android 14; Mobile)",
               "Accept": "text/event-stream", "Content-Type": "application/json",
               "oai-client-type": "android", "oai-device-id": str(uuid.uuid4())}
    payload = {"action": "next",
               "messages": [{"id": str(uuid.uuid4()), "author": {"role": "user"},
                             "content": {"content_type": "text", "parts": [MESSAGE]}}],
               "model": MODEL, "parent_message_id": str(uuid.uuid4()), "stream": True}
    t0 = time.time(); first = None; out = ""; err = None; status = None
    try:
        r = requests.post(URL, headers=headers, json=payload, stream=True, timeout=(10, 120))
        status = r.status_code
        if status != 200:
            print(f"[!] HTTP {status}: {r.text[:200]}")
            return
        for line in r.iter_lines(decode_unicode=True):
            if not line or not line.startswith("data: "):
                continue
            d = line[6:]
            if d == "[DONE]":
                break
            try:
                o = json.loads(d)
            except Exception:
                continue
            if o.get("error"):
                err = str(o["error"])[:180]
            m = o.get("message")
            if not m or m.get("author", {}).get("role") != "assistant":
                continue
            parts = m.get("content", {}).get("parts", [])
            if parts and isinstance(parts[0], str) and len(parts[0]) >= len(out):
                if first is None and parts[0]:
                    first = time.time()
                delta = parts[0][len(out):]
                if delta:
                    sys.stdout.write(delta)
                    sys.stdout.flush()
                    out = parts[0]
        r.close()
    except Exception as e:
        err = f"{type(e).__name__}: {str(e)[:160]}"
    wall = time.time() - t0
    print("\n" + "-" * 55)
    print(f"status={status} chars_in={len(MESSAGE)} chars_out={len(out)} "
          f"ttft={round(first-t0,2) if first else None}s wall={round(wall,2)}s")
    if err:
        print("error=" + err)

if __name__ == "__main__":
    main()
