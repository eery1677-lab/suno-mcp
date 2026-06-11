import asyncio
import os
import sys
import re
from playwright.async_api import async_playwright

# 공용 파이프라인 워크스페이스
PIPELINE_WORKSPACE_DIR = r"C:\Users\User\Documents\Auto_Pipeline_Workspace"
if not os.path.exists(PIPELINE_WORKSPACE_DIR):
    os.makedirs(PIPELINE_WORKSPACE_DIR)

async def check_login(page):
    await asyncio.sleep(3)
    if await page.locator("text='Sign In'").count() > 0 or await page.locator("text='Sign Up'").count() > 0:
        return False
    return True

async def main():
    target_title = "요게벳의 눈물"
    target_duration = "4:53"
    user_data_dir = os.path.join(os.getcwd(), 'suno_chrome_profile')
    
    async with async_playwright() as p:
        print("🚀 [브라우저 가동] 대장님이 픽하신 4:53 버전의 요게벳의 눈물을 다운로드하기 위해 크롬을 실행합니다! 🤓🎹")
        context = await p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False,
            channel="chrome",
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        page = await context.new_page()
        print(">> Suno 라이브러리 접속 중...")
        await page.goto("https://suno.com/library", wait_until="domcontentloaded")
        
        if not await check_login(page):
            print("🚨 로그인이 안 되어 있습니다! 대장님의 수동 로그인을 대기합니다 (30초)...")
            await asyncio.sleep(30)
            
        print(f">> '{target_title}' ({target_duration}) 곡 탐색 중...")
        song_id = None
        
        # 10초간 곡 로딩 대기 및 화면 렌더링 확인
        await asyncio.sleep(5)
        
        try:
            # 텍스트 기반 핀포인트 조준
            # 요게벳의 눈물과 4:53이 동시에 들어있는 카드 요소를 찾습니다.
            target_locator = page.locator(f"//div[contains(., '{target_title}') and contains(., '{target_duration}')]//a[contains(@href, '/song/')]").first
            if await target_locator.count() == 0:
                # 대안 셀렉터: 일반 곡 행에서 찾기
                target_locator = page.locator(f"a[href*='/song/']:has-text('{target_title}'):has-text('{target_duration}')").first
            if await target_locator.count() == 0:
                # 텍스트가 쪼개져 있는 경우를 대비해 상위 카드 찾기
                target_locator = page.locator(f"div:has-text('{target_title}'):has-text('{target_duration}') a[href*='/song/']").first
            
            if await target_locator.count() > 0:
                href = await target_locator.get_attribute("href")
                if href and "/song/" in href:
                    match = re.search(r"/song/([a-zA-Z0-9\-]+)", href)
                    if match:
                        song_id = match.group(1)
                        print(f"🎉 픽하신 곡 감지 성공! Song ID: {song_id}")
            else:
                # 혹시 못 찾았다면 화면에 뜬 최상단 요게벳의 눈물 곡으로 백업 매칭
                print(">> 4:53 매칭 실패, 최상단 요게벳의 눈물 곡으로 대체 탐색합니다...")
                backup_locator = page.locator("a[href*='/song/']:has-text('요게벳의 눈물')").first
                if await backup_locator.count() > 0:
                    href = await backup_locator.get_attribute("href")
                    match = re.search(r"/song/([a-zA-Z0-9\-]+)", href)
                    if match:
                        song_id = match.group(1)
                        print(f"🎉 대체 곡 감지 성공! Song ID: {song_id}")
        except Exception as e:
            print(f"❌ 핀포인트 곡 탐색 예외 발생: {e}")
            
        if not song_id:
            print("🚨 4:53 버전의 요게벳의 눈물 곡 ID를 자동 감지하지 못했습니다. 브라우저에서 대장님이 픽하신 주소를 복사해 주셔야 할 수도 있습니다.")
            await context.close()
            return
            
        # 다운로드 프로세스 가동
        print(f">> 곡 {song_id} 다운로드 페이지 진입 중...")
        try:
            await page.goto(f"https://suno.com/song/{song_id}", wait_until="domcontentloaded")
            await asyncio.sleep(4)
            
            # 더보기 메뉴 클릭
            more_btn = page.locator("button[aria-label='More options'], button:has-text('...')").first
            await more_btn.click()
            await asyncio.sleep(1)
            
            # Download 메뉴에 호버
            download_menu = page.locator("text='Download'").first
            await download_menu.hover()
            await asyncio.sleep(1)
            
            # Audio 다운로드 클릭
            download_option = page.locator("text='Audio', text='WAV Audio', text='Download Audio'").first
            print(">> 오디오 파일 다운로드 개시...")
            
            async with page.expect_download(timeout=120000) as download_info:
                await download_option.click()
                
            download = await download_info.value
            filename = f"suno_liked_{song_id}.wav"
            filepath = os.path.join(PIPELINE_WORKSPACE_DIR, filename)
            
            await download.save_as(filepath)
            print(f"🎉 음원 다운로드 최종 성공! 저장 경로: {filepath}")
            
            # 다음 단계를 위해 환경변수/설정 업데이트용 텍스트 파일 저장
            # CapCut MCP와 비주얼 생성을 위해 다운로드된 파일 경로를 공유 폴더에 적어둡니다.
            meta_path = os.path.join(PIPELINE_WORKSPACE_DIR, "latest_suno_song.txt")
            with open(meta_path, "w", encoding="utf-8") as f:
                f.write(filepath)
                
            await context.close()
            print("🎉 모든 수확 및 저장 완료!")
        except Exception as e:
            print(f"❌ 다운로드 과정 중 에러 발생: {e}")
            await context.close()

if __name__ == "__main__":
    asyncio.run(main())
