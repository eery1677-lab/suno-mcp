import asyncio
import os
import sys
from playwright.async_api import async_playwright

async def check_login(page):
    # 대장님이 로그인 상태를 확인하고 필요시 로그인할 수 있도록 20초간 넉넉하게 대기합니다.
    print(">> [Suno 세션 확인] 대장님! 브라우저 창에서 로그인 상태를 20초간 유지/대기합니다...")
    print("   (로그인이 풀려있다면 화면 오른쪽 상단에서 Sign In을 눌러 로그인해 주세요!)")
    await asyncio.sleep(20)
    
    # Sign In 또는 Sign Up 텍스트 존재 여부로 간접 체크
    if await page.locator("text='Sign In'").count() > 0 or await page.locator("text='Sign Up'").count() > 0:
        print("🚨 경고: 로그인이 되어 있지 않은 것 같습니다! 로그인을 완료해 주세요.")
        # 로그인이 안 됐더라도 대장님이 수동 조작하실 수 있도록 20초 더 연장 대기
        print("   -> 대장님의 수동 로그인을 위해 20초 추가 연장 대기합니다...")
        await asyncio.sleep(20)
        
    return True

async def generate_custom_playwright_debug(lyrics: str, style: str, title: str):
    user_data_dir = os.path.join(os.getcwd(), 'suno_chrome_profile')
    
    async with async_playwright() as p:
        print("🚀 [브라우저 가동] 대장님 화면에 크롬 창이 열립니다! 🤓🎬")
        context = await p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False,
            channel="chrome",
            args=["--disable-blink-features=AutomationControlled"] # 봇 탐지 방지
        )
        
        page = await context.new_page()
        print(">> Suno 생성 페이지 접속 중...")
        await page.goto("https://suno.com/create", wait_until="domcontentloaded")
        
        # 로그인 대기 및 점검
        await check_login(page)
            
        print(">> Custom/Advanced 모드 활성화 여부 확인 중...")
        try:
            # 가사창이 이미 화면에 보이는지 먼저 검사합니다. (visible한 것만 체크)
            lyrics_box_check = page.locator("textarea[placeholder*='lyrics' i]:visible, textarea[placeholder*='rhymes' i]:visible").first
            if await lyrics_box_check.is_visible():
                print(">> 가사 입력창이 이미 보입니다. Custom 모드가 활성화 상태이므로 전환을 건너뜁니다.")
            else:
                print(">> Custom 모드가 비활성화 상태입니다. 활성화 버튼 클릭을 시도합니다...")
                advanced_btn = None
                locators_to_try = [
                    "button:has-text('Custom')",
                    "button:has-text('Advanced')",
                    "[role='switch']:has-text('Custom')",
                    "[role='switch']:has-text('Advanced')",
                    "text=Custom",
                    "text=Advanced"
                ]
                for selector in locators_to_try:
                    try:
                        btn = page.locator(selector).first
                        if await btn.is_visible():
                            advanced_btn = btn
                            break
                    except Exception:
                        continue
                
                if advanced_btn:
                    await advanced_btn.click()
                    print(">> Custom/Advanced 버튼을 클릭했습니다!")
                    await asyncio.sleep(2)
                else:
                    print(">> Custom/Advanced 버튼이 화면에 보이지 않거나 찾을 수 없습니다. 기본 폼 구조에 의존합니다.")
            
            # 가사 입력 (포인터 가로채기 우회를 위해 클릭 없이 바로 fill 호출)
            print(">> 가사(Lyrics) 입력창 채우는 중...")
            lyrics_box = page.locator("textarea[placeholder*='lyrics' i]:visible, textarea[placeholder*='rhymes' i]:visible, textarea:visible").first
            await lyrics_box.click(force=True)
            await lyrics_box.fill("")
            await lyrics_box.fill(lyrics)
            await asyncio.sleep(1)
            
            # 스타일 입력
            print(">> 스타일 프롬프트 입력창 채우는 중...")
            # 가사창과 겹치는 현상을 원천 방지하기 위해 가사 관련 placeholder가 없는 textarea를 필터링합니다.
            style_box = page.locator("textarea[placeholder*='style' i]:visible, textarea[placeholder*='genres' i]:visible").first
            if await style_box.count() > 0:
                style_box = page.locator("textarea:visible").filter(has_not=page.locator("textarea[placeholder*='lyrics' i], textarea[placeholder*='rhymes' i]")).first
            
            if not await style_box.is_visible() or await style_box.count() == 0:
                style_box = page.locator("textarea:visible").nth(1)
            
            await style_box.click(force=True)
            await style_box.fill("")
            await style_box.fill(style)
            await asyncio.sleep(1)
            
            # 제목 입력
            print(">> 곡 제목(Title) 입력창 채우는 중...")
            # Song Title (Optional)에 핀포인트로 정확히 일치되도록 1순위 타겟 지정
            title_box = page.locator("input[placeholder*='Song Title' i]:visible, input[placeholder*='title' i]:visible, input[placeholder*='Title']:visible").first
            await title_box.click(force=True)
            await title_box.fill("")
            await title_box.fill(title)
            await asyncio.sleep(2)
            
            print(">> 대장님! 입력된 텍스트 확인 및 캡챠 해결을 위해 15초간 대기합니다. (수동으로 만지셔도 됩니다!)")
            await asyncio.sleep(15)
            
            print(">> Create 버튼 클릭 시도...")
            create_btn = page.locator("button:has-text('Create'), button[aria-label='Create'], button:has-text('Make a song')").first
            await create_btn.click()
            print("🎉 음악 생성 요청 대성공! 곡이 구워질 때까지 브라우저 창을 120초 동안 켜둡니다! 🤓🎹")
            await asyncio.sleep(120)
            
            await context.close()
        except Exception as e:
            print(f"❌ 에러 발생: {e}")
            print(">> 대장님이 화면 상태를 확인하실 수 있도록 브라우저를 60초간 열어둡니다...")
            await asyncio.sleep(60)
            await context.close()

async def main():
    lyrics = """[Intro]
(아련한 어쿠스틱 기타와 애절한 피아노 선율)

[Verse 1]
갈대로 엮은 작은 상자
내 소중한 아이를 담아
흐르는 강물에 띄우며
눈물로 주를 바라보네

[Pre-Chorus]
엄마의 손은 너무 약해
이 세상을 이길 힘 없으니
하늘의 아버지 그 손에
내 아이의 생명 맡기네

[Chorus 1]
주님 손에 다 맡깁니다
주의 날개 아래 안으사
거친 물결이 덮쳐와도
안전하게 지켜주소서

[Interlude]
(바이올린과 첼로의 가슴 먹먹한 간주)

[Verse 2]
강물 위로 흘러가는 상자
멀어져 가는 내 사랑아
가슴이 찢어지듯 아파도
주의 평안이 너를 덮길

[Pre-Chorus]
부모의 기도는 약하나
일하시는 주님 크시니
자비로운 주의 눈빛으로
내 아이를 인도하소서

[Chorus 2]
주님 손에 다 맡깁니다
주의 날개 아래 안으사
거친 물결이 덮쳐와도
안전하게 지켜주소서

[Bridge]
내 손을 이제 놓습니다
주님의 큰 손이 잡으소서
너의 평생의 삶 가운데
임마누엘 함께하소서

[Final Chorus]
주님 손에 다 맡깁니다
주의 날개 아래 안으사
거친 물결이 덮쳐와도
안전하게 지켜주소서

[Outro]
너를 사랑한다 내 아이야
주가 너를 지키시리라"""

    style = "Korean emotional cinematic CCM, powerful tearful female vocal, slow tempo, minor key, 72bpm, violin, cello"
    title = "요게벳의 눈물 (Jochebed's Tears)"
    
    await generate_custom_playwright_debug(lyrics, style, title)

if __name__ == "__main__":
    asyncio.run(main())
