import json
import time
import re
import platform
import subprocess
from pathlib import Path
import httpx
import websocket

CDP_PORT = 9224
SUNO_URL = "https://suno.com/"

def launch_chrome(port: int):
    system = platform.system()
    if system == "Darwin":
        chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    elif system == "Linux":
        import shutil
        chrome_path = shutil.which("google-chrome") or shutil.which("chromium")
    elif system == "Windows":
        chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    else:
        return None

    profile_dir = Path.home() / ".suno-mcp" / "chrome-profile"
    profile_dir.mkdir(parents=True, exist_ok=True)

    args = [
        chrome_path,
        f"--remote-debugging-port={port}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        f"--user-data-dir={profile_dir}",
        "--remote-allow-origins=*",
    ]
    
    process = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(3)
    return process

def get_debugger_url(port: int):
    try:
        response = httpx.get(f"http://localhost:{port}/json/version", timeout=5)
        return response.json().get("webSocketDebuggerUrl")
    except Exception:
        return None

def find_or_create_page(port: int):
    from urllib.parse import quote
    try:
        pages = httpx.get(f"http://localhost:{port}/json", timeout=5).json()
        for page in pages:
            if "suno.com" in page.get("url", ""):
                return page
        
        encoded_url = quote(SUNO_URL, safe="")
        response = httpx.put(f"http://localhost:{port}/json/new?{encoded_url}", timeout=15)
        if response.status_code == 200:
            return response.json()
            
        response = httpx.put(f"http://localhost:{port}/json/new", timeout=10)
        if response.status_code == 200:
            page = response.json()
            ws_url = page.get("webSocketDebuggerUrl")
            if ws_url:
                execute_cdp(ws_url, "Page.enable")
                execute_cdp(ws_url, "Page.navigate", {"url": SUNO_URL})
            return page
    except Exception as e:
        print(f"Page error: {e}")
    return None

def execute_cdp(ws_url: str, method: str, params: dict = None):
    ws = websocket.create_connection(ws_url, timeout=30)
    try:
        command = {"id": 1, "method": method, "params": params or {}}
        ws.send(json.dumps(command))
        while True:
            response = json.loads(ws.recv())
            if response.get("id") == 1:
                return response.get("result", {})
    finally:
        ws.close()

def get_cookies(ws_url: str):
    result = execute_cdp(ws_url, "Network.getCookies")
    return result.get("cookies", [])

def main():
    print("====================================")
    print("Suno 자동 인증 도구 실행 중...")
    print("====================================")
    process = launch_chrome(CDP_PORT)
    if not process:
        print("오류: 크롬 실행 실패")
        return
        
    for _ in range(5):
        debugger_url = get_debugger_url(CDP_PORT)
        if debugger_url:
            break
        time.sleep(1)
        
    page = find_or_create_page(CDP_PORT)
    if not page:
        print("오류: Suno 페이지 생성 실패")
        return
        
    ws_url = page.get("webSocketDebuggerUrl")
    if not ws_url:
        print("오류: WebSocket URL을 찾을 수 없습니다.")
        return
        
    print("\nSuno 창이 열렸습니다. 브라우저에서 구글/디스코드 등 로그인을 진행해주세요.")
    print("로그인이 감지되면 자동으로 쿠키를 추출하여 .env에 저장합니다...")
    print("(취소하려면 Ctrl+C를 누르세요)\n")
    
    env_path = Path("C:/Users/User/Documents/suno-mcp/Suno-API/.env")
    
    while True:
        try:
            cookies_list = get_cookies(ws_url)
            cookies_dict = {c["name"]: c["value"] for c in cookies_list}
            
            session_key = next((k for k in cookies_dict if k.startswith("__session")), None)
            if session_key:
                print(f">> 실제 로그인 세션({session_key}) 감지 완료! 쿠키 추출 중...")
                cookie_str = "; ".join([f"{k}={v}" for k, v in cookies_dict.items()])
                
                # SESSION_ID 추출 로직
                session_id = ""
                try:
                    payload = cookies_dict[session_key].split(".")[1]
                    payload += "=" * ((4 - len(payload) % 4) % 4)
                    import base64, json
                    decoded = base64.b64decode(payload).decode("utf-8")
                    session_id = json.loads(decoded).get("sid", "")
                except Exception:
                    pass
                
                if not session_id and "clerk_active_context" in cookies_dict:
                    session_id = cookies_dict["clerk_active_context"].split(":")[0]
                
                if env_path.exists():
                    with open(env_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    
                    if "COOKIE=" in content:
                        content = re.sub(r"COOKIE=.*", f"COOKIE={cookie_str}", content)
                    else:
                        content += f"\nCOOKIE={cookie_str}\n"
                        
                    if "SESSION_ID=" in content:
                        content = re.sub(r"SESSION_ID=.*", f"SESSION_ID={session_id}", content)
                    else:
                        content += f"\nSESSION_ID={session_id}\n"
                        
                    with open(env_path, "w", encoding="utf-8") as f:
                        f.write(content)
                    print(f">> 성공! {env_path.name} 파일에 쿠키와 세션ID가 성공적으로 덮어써졌습니다.")
                else:
                    print(">> Suno-API 폴더 내에 .env 파일이 없습니다. 새로 생성합니다.")
                    with open(env_path, "w", encoding="utf-8") as f:
                        f.write(f"COOKIE={cookie_str}\n")
                    print(">> 성공!")
                break
                
            time.sleep(3)
        except Exception as e:
            print(f"오류 발생: {e}")
            break
    
    print("\n인증 완료. 크롬 브라우저를 닫습니다...")
    try:
        process.terminate()
        process.wait(timeout=5)
    except Exception:
        try:
            process.kill()
        except:
            pass

if __name__ == "__main__":
    main()
