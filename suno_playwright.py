import asyncio
import os
import re
from playwright.async_api import async_playwright

# 공용 파이프라인 워크스페이스
PIPELINE_WORKSPACE_DIR = r"C:\Users\User\Documents\Auto_Pipeline_Workspace"
if not os.path.exists(PIPELINE_WORKSPACE_DIR):
    os.makedirs(PIPELINE_WORKSPACE_DIR)

async def _get_context(p):
    user_data_dir = os.path.join(os.getcwd(), 'suno_chrome_profile')
    context = await p.chromium.launch_persistent_context(
        user_data_dir=user_data_dir,
        headless=False,
        channel="chrome",
        args=["--disable-blink-features=AutomationControlled"]
    )
    return context

async def check_login(page):
    await asyncio.sleep(5)
    if await page.locator("text='Sign In'").count() > 0 or await page.locator("text='Sign Up'").count() > 0:
        print("🚨 로그인이 필요합니다!")
        return False
    return True

async def create_workspace_playwright(name: str):
    async with async_playwright() as p:
        context = await _get_context(p)
        page = await context.new_page()
        await page.goto("https://suno.com/create", wait_until="domcontentloaded")
        if not await check_login(page):
            await context.close()
            return {"status": "error", "message": "로그인이 필요합니다."}
            
        print(f">> 워크스페이스 '{name}' 생성 시도...")
        try:
            btn = page.locator("text='Create New Workspace'").first
            await btn.click()
            await asyncio.sleep(1)
            
            input_box = page.locator("input[placeholder*='Workspace'], input[type='text']").first
            await input_box.fill(name)
            
            save_btn = page.locator("button:has-text('Save'), button:has-text('Create')").last
            await save_btn.click()
            
            await asyncio.sleep(2)
            print(">> 워크스페이스 생성 성공!")
            await context.close()
            return {"status": "success", "message": f"Workspace '{name}' created."}
        except Exception as e:
            await context.close()
            return {"status": "error", "message": str(e)}

async def generate_custom_playwright(lyrics: str, style: str, title: str, instrumental: bool, workspace_name: str):
    async with async_playwright() as p:
        context = await _get_context(p)
        page = await context.new_page()
        await page.goto("https://suno.com/create", wait_until="domcontentloaded")
        if not await check_login(page):
            await context.close()
            return {"status": "error", "message": "로그인이 필요합니다."}
            
        print(">> Custom/Advanced 모드 활성화...")
        try:
            advanced_btn = page.locator("text='Advanced', text='Custom'").first
            if await advanced_btn.is_visible():
                await advanced_btn.click()
                await asyncio.sleep(1)
            
            if workspace_name:
                print(f">> 워크스페이스 '{workspace_name}' 선택 시도...")
                ws_element = page.locator(f"text='{workspace_name}'").first
                if await ws_element.is_visible():
                    await ws_element.click()
                
            if instrumental:
                inst_toggle = page.locator("text='Instrumental'").first
                if await inst_toggle.is_visible():
                    await inst_toggle.click()
                    
            if lyrics and not instrumental:
                lyrics_box = page.locator("textarea[placeholder*='Lyrics'], textarea[placeholder*='Write your rhymes']").first
                if await lyrics_box.is_visible():
                    await lyrics_box.fill(lyrics)
            
            if style:
                style_box = page.locator("textarea[placeholder*='Style'], input[placeholder*='Style'], textarea[placeholder*='Pop, Rock']").first
                if await style_box.is_visible():
                    await style_box.fill(style)
                    
            if title:
                title_box = page.locator("input[placeholder*='Title']").first
                if await title_box.is_visible():
                    await title_box.fill(title)
                    
            print(">> Create 버튼 클릭...")
            create_btn = page.locator("button:has-text('Create')").first
            if await create_btn.count() == 0:
                create_btn = page.locator("button[aria-label='Create']").first
                
            async with page.expect_response(lambda response: "/api/generate/v2-web/" in response.url and response.request.method == "POST", timeout=60000) as response_info:
                await create_btn.click()
                
            response = await response_info.value
            json_data = await response.json()
            print(">> 🎉 음악 생성 요청 성공! 서버 응답 수신 완료!")
            
            await context.close()
            return {"status": "success", "data": json_data}
            
        except Exception as e:
            print(f">> ❌ 에러 발생: {e}")
            await context.close()
            return {"status": "error", "message": str(e)}

async def download_media_playwright(song_id: str, format_type: str):
    async with async_playwright() as p:
        context = await _get_context(p)
        page = await context.new_page()
        await page.goto(f"https://suno.com/song/{song_id}", wait_until="domcontentloaded")
        if not await check_login(page):
            await context.close()
            return {"status": "error", "message": "로그인이 필요합니다."}
            
        print(f">> 곡 {song_id} 다운로드 메뉴 접근...")
        try:
            more_btn = page.locator("button[aria-label='More options'], button:has-text('...')").first
            await more_btn.click()
            await asyncio.sleep(1)
            
            download_menu = page.locator("text='Download'").first
            await download_menu.hover()
            await asyncio.sleep(1)
            
            target_text = "WAV Audio" if format_type.lower() == 'wav' else "Video"
            download_option = page.locator(f"text='{target_text}'").first
            
            print(f">> {target_text} 다운로드 대기 중...")
            async with page.expect_download(timeout=120000) as download_info:
                await download_option.click()
                
            download = await download_info.value
            
            ext = "wav" if format_type.lower() == 'wav' else "mp4"
            filename = f"suno_{song_id}.{ext}"
            filepath = os.path.join(PIPELINE_WORKSPACE_DIR, filename)
            
            await download.save_as(filepath)
            print(f">> 다운로드 성공: {filepath}")
            
            await context.close()
            return {"status": "success", "filepath": filepath}
            
        except Exception as e:
            print(f">> ❌ 다운로드 에러 발생: {e}")
            await context.close()
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    pass
