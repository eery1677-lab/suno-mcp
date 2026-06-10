import asyncio
import os
from playwright.async_api import async_playwright

async def generate_music_playwright(prompt: str):
    print("====================================")
    print("🎵 Playwright Suno 에이전트 가동 🎵")
    print("====================================")
    
    # 현재 폴더에 전용 크롬 프로필 생성 (사용자 평소 크롬과 충돌 방지)
    user_data_dir = os.path.join(os.getcwd(), 'suno_chrome_profile')
    
    async with async_playwright() as p:
        print(">> 전용 크롬 브라우저를 시작합니다...")
        
        # 브라우저 실행 (눈에 보이게 headless=False)
        context = await p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False,
            channel="chrome", # 시스템에 설치된 실제 크롬 사용
            args=["--disable-blink-features=AutomationControlled"] # 봇 탐지 우회
        )
        
        page = await context.new_page()

        print(">> Suno 홈페이지 접속 중...")
        await page.goto("https://suno.com/create", wait_until="domcontentloaded")
        
        # 로그인 체크
        print(">> 로그인 상태를 확인합니다...")
        # 10초 정도 여유를 주고 Sign In 요소가 있는지 확인
        await asyncio.sleep(5)
        sign_in_elements = await page.locator("text='Sign In'").count()
        sign_up_elements = await page.locator("text='Sign Up'").count()
        
        if sign_in_elements > 0 or sign_up_elements > 0:
            print("================================================================")
            print("🚨 로그인이 필요합니다! 열린 창에서 구글/디스코드 로그인을 완료해주세요.")
            print("🚨 로그인이 완료되면 이 창은 그대로 두시고, 스크립트를 다시 실행해주세요!")
            print("================================================================")
            await asyncio.sleep(600)
            return {"status": "error", "message": "로그인이 필요합니다."}
        else:
            print(">> 로그인 확인 완료! (정상)")
        
        print(">> 입력창 대기 중...")
        try:
            # 기본적으로 보이는 textarea를 찾음
            textarea = page.locator("textarea:visible").first
            if await textarea.count() == 0:
                print(">> 보이는 textarea가 없습니다. input 요소를 찾습니다...")
                import re
                textarea = page.get_by_placeholder(re.compile("song", re.IGNORECASE)).first
            
            await textarea.wait_for(state="visible", timeout=15000)
        except Exception as e:
            print(">> 입력창을 찾을 수 없습니다! 화면의 텍스트를 출력합니다.")
            print(await page.locator("body").inner_text())
            raise e
        
        print(f">> 프롬프트 입력: {prompt}")
        await textarea.click()
        await textarea.fill(prompt)
        await asyncio.sleep(1)
        
        print(">> Create(만들기) 버튼 클릭 중...")
        create_btn = page.locator("button:has-text('Create')").first
        if await create_btn.count() == 0:
            create_btn = page.locator("button[aria-label='Create']").first
            
        print(">> API 응답 대기 중 (최대 60초, 캡챠가 뜰 경우 직접 풀어주세요!)...")
        try:
            async with page.expect_response(lambda response: "/api/generate/v2-web/" in response.url and response.request.method == "POST", timeout=60000) as response_info:
                await create_btn.click()
                
            response = await response_info.value
            json_data = await response.json()
            print(">> 🎉 음악 생성 성공! 서버 응답 수신 완료!")
            
            await context.close()
            return {"status": "success", "data": json_data}
            
        except Exception as e:
            print(f">> ❌ 에러 발생: {e}")
            await context.close()
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    asyncio.run(generate_music_playwright("퇴근길에 듣기 좋은 신나는 K-Pop 아이돌 스타일 곡"))
