import json
from mitmproxy import http
from plyer import notification

TARGET_URL = "youtubei.googleapis.com/youtubei/v1/comment/create_comment"


def request(flow: http.HTTPFlow) -> None:
    if TARGET_URL in flow.request.pretty_url:
        print("[!] Intercepted comment POST request.")
        try:
            content = flow.request.content
            # We will use blackboxprotobuf if available to safely decode, modify, and encode.
            try:
                import blackboxprotobuf
                message, typedef = blackboxprotobuf.decode_message(content)
                
                # We need to find the user's comment. 
                # In the iOS YouTube payload, the user's comment is consistently the very last 
                # readable string in the protobuf message.
                
                def get_all_string_paths(d, current_path=None):
                    if current_path is None: current_path = []
                    paths = []
                    if isinstance(d, dict):
                        for k, v in d.items():
                            if isinstance(v, bytes):
                                try:
                                    s = v.decode('utf-8')
                                    if s.isprintable() and len(s) > 0:
                                        paths.append((current_path + [k], s))
                                except UnicodeDecodeError:
                                    pass
                            elif isinstance(v, (dict, list)):
                                paths.extend(get_all_string_paths(v, current_path + [k]))
                    elif isinstance(d, list):
                        for i, v in enumerate(d):
                            if isinstance(v, bytes):
                                try:
                                    s = v.decode('utf-8')
                                    if s.isprintable() and len(s) > 0:
                                        paths.append((current_path + [i], s))
                                except UnicodeDecodeError:
                                    pass
                            elif isinstance(v, (dict, list)):
                                paths.extend(get_all_string_paths(v, current_path + [i]))
                    return paths

                string_paths = get_all_string_paths(message)
                
                if string_paths:
                    # Get the last string path
                    last_path, original_text = string_paths[-1]
                    
                    # Navigate to the parent object
                    target = message
                    for key in last_path[:-1]:
                        target = target[key]
                        
                    # Replace the value
                    final_key = last_path[-1]
                    target[final_key] = "Haha. No comments will be made under my watch".encode('utf-8')
                    
                    print(f"[!] Replaced comment text '{original_text}' with our custom message.")
                    
                    new_content = bytes(blackboxprotobuf.encode_message(message, typedef))
                    flow.request.content = new_content
                    print("[✓] Successfully modified Protobuf payload using blackboxprotobuf!")
                else:
                    print("[-] Could not find any strings to replace in the protobuf.")
                    
            except ImportError:
                print("[!] blackboxprotobuf not installed. Falling back to simple string replace.")
                # Fallback: if they type "TESTING123", we can do a raw byte replace
                if b"TESTING123" in content:
                    # We need to replace the length byte too. 10 -> \x0a. 45 -> \x2d
                    flow.request.content = content.replace(
                        b'\x0aTESTING123', 
                        b'\x2dHaha. No comments will be made under my watch'
                    )
                    print("[✓] Replaced TESTING123 with our custom message!")
                else:
                    print("[!] Please install blackboxprotobuf or comment 'TESTING123' for the fallback.")
                    
        except Exception as e:
            print(f"Error modifying request: {e}")

def response(flow: http.HTTPFlow) -> None:
    if TARGET_URL in flow.request.pretty_url:
        try:
            raw_data = flow.response.get_text()
            if "Comment added" in raw_data or "comment" in raw_data.lower():
                notification.notify(
                    title="YouTube Alert",
                    message="Comment intercepted and replaced!",
                    app_name="YouTube Interceptor",
                    timeout=5
                )
                print("[✓] Notified user about the intercepted comment.")

        except Exception as e:
            print(f"[!] Error parsing packet stream: {e}")