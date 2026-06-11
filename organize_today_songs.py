import asyncio
import os
import sys
from playwright.async_api import async_playwright

async def check_login(page):
    await asyncio.sleep(3)
    if await page.locator("text='Sign In'").count() > 0 or await page.locator("text='Sign Up'").count() > 0:
        print("🚨 경고: 로그인이 되어 있지 않은 것 같습니다!")
        return False
    return True

async def main():
    workspace_name = "2026-06-11"
    user_data_dir = os.path.join(os.getcwd(), 'suno_chrome_profile')
    
    async with async_playwright() as p:
        print("🚀 [브라우저 가동] 대장님 화면에 정리용 크롬 창이 열립니다! 🤓📁")
        context = await p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False,
            channel="chrome",
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        page = await context.new_page()
        print(">> Suno 라이브러리 페이지 접속 중...")
        await page.goto("https://suno.com/library", wait_until="domcontentloaded")
        
        # 로그인 상태 검사 (5초 대기)
        if not await check_login(page):
            print(">> 대장님! 로그인이 필요합니다. 브라우저에서 로그인을 마치시면 코드가 이어집니다 (30초 대기)...")
            await asyncio.sleep(30)
            
        print(f">> 워크스페이스 '{workspace_name}' 생성 여부 체크 중...")
        
        # 워크스페이스 목록에서 2026-06-11이 이미 있는지 검사
        ws_exists = False
        try:
            ws_element = page.locator(f"text='{workspace_name}'").first
            if await ws_element.is_visible():
                print(f">> '{workspace_name}' 폴더가 이미 존재합니다!")
                ws_exists = True
        except Exception:
            pass
            
        if not ws_exists:
            print(f">> '{workspace_name}' 폴더(워크스페이스) 생성을 시도합니다...")
            try:
                # 워크스페이스 만들기 단추 클릭
                create_ws_btn = None
                locators_to_try = [
                    "button:has-text('Create New Workspace')",
                    "button:has-text('New Workspace')",
                    "text=Create New Workspace"
                ]
                for selector in locators_to_try:
                    try:
                        btn = page.locator(selector).first
                        if await btn.is_visible():
                            create_ws_btn = btn
                            break
                    except Exception:
                        continue
                
                if create_ws_btn:
                    await create_ws_btn.click()
                    await asyncio.sleep(1)
                    
                    # 이름 입력창 채우기
                    name_input = page.locator("input[placeholder*='Workspace'], input[placeholder*='name' i], input[type='text']").first
                    await name_input.fill(workspace_name)
                    await asyncio.sleep(1)
                    
                    # 저장 버튼 클릭
                    save_btn = page.locator("button:has-text('Save'), button:has-text('Create')").last
                    await save_btn.click()
                    print(f"🎉 워크스페이스 '{workspace_name}' 생성 성공!")
                    await asyncio.sleep(2)
                else:
                    print(">> 워크스페이스 생성 버튼을 찾을 수 없습니다. 대장님 화면에서 수동 생성이 필요할 수 있습니다.")
            except Exception as e:
                print(f"❌ 워크스페이스 생성 실패: {e}")
                
        # 오늘 생성된 곡들을 새 폴더로 이동시키는 작업 시도
        print(">> 오늘 생성된 곡들을 새 폴더로 정리하는 중...")
        try:
            # My Workspace 혹은 최근 생성 목록 페이지로 이동
            await page.goto("https://suno.com/create", wait_until="domcontentloaded")
            await asyncio.sleep(3)
            
            # 오늘 생성된 곡 제목 키워드들
            today_titles = ["요게벳의 눈물", "갈대상자 눈물", "갈대로 엮은 상자", "Jochebed"]
            
            for title in today_titles:
                # 해당 제목을 가진 곡의 옵션 단추(...)를 찾습니다.
                # 곡 목록 카드에서 제목이 포함된 카드의 더보기 단추 매칭
                more_btns = page.locator(f"div:has-text('{title}') button[aria-label='More options'], div:has-text('{title}') button:has-text('...')")
                count = await more_btns.count()
                print(f">> '{title}' 제목의 곡 {count}개 감지. 이동을 시도합니다...")
                
                for i in range(count):
                    try:
                        # 더보기 버튼 클릭
                        btn = more_btns.nth(i)
                        if await btn.is_visible():
                            await btn.click()
                            await asyncio.sleep(1)
                            
                            # Move to Workspace 또는 Move to... 메뉴 클릭
                            move_menu = page.locator("text='Move to Workspace', text='Move to'").first
                            if await move_menu.is_visible():
                                await move_menu.hover()
                                await asyncio.sleep(1)
                                
                                # 대상 워크스페이스 선택
                                target_ws = page.locator(f"text='{workspace_name}'").first
                                if await target_ws.is_visible():
                                    await target_ws.click()
                                    print(f"   -> 곡 '{title}'을 {workspace_name} 폴더로 이동 완료!")
                                    await asyncio.sleep(2)
                                else:
                                    # 메뉴가 닫히지 않도록 ESC 입력
                                    await page.keyboard.press("Escape")
                            else:
                                await page.keyboard.press("Escape")
                    except Exception as ex:
                        print(f"   -> 곡 이동 오류: {ex}")
                        try:
                            await page.keyboard.press("Escape")
                        except:
                            pass
                        continue
        except Exception as e:
            print(f"❌ 곡 정리 이동 과정 중 예외 발생: {e}")
            
        print("🎉 모든 정리 작업이 완료되었습니다! 대장님이 확인하실 수 있도록 브라우저를 60초간 열어둡니다.")
        await asyncio.sleep(60)
        await context.close()

if __name__ == "__main__":
    asyncio.run(main())
