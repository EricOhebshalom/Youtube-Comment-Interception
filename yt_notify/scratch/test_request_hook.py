import json
from mitmproxy import http

TARGET_URL = "youtubei.googleapis.com/youtubei/v1/comment/create_comment"

def request(flow: http.HTTPFlow) -> None:
    if TARGET_URL in flow.request.pretty_url:
        print("[!] Intercepted comment POST request.")
        try:
            # YouTube API uses JSON bodies with a highly obfuscated structure 
            # Or URL encoded payload, we should try parsing it
            text = flow.request.get_text()
            print(f"[Request body snippet]: {text[:200]}")
            
            # Simple string replacement on the raw text
            # This is risky for complex JSON but will show us if mitmproxy allows modification
            
        except Exception as e:
            print(f"Error reading request: {e}")
