import asyncio
from google.antigravity import Agent, LocalAgentConfig, CapabilitiesConfig
from google.antigravity.utils.interactive import run_interactive_loop
from google.antigravity.types import McpStdioServer
from google.antigravity.hooks.policy import allow, ask_user

async def approval_handler(call):
    import asyncio
    print(f"\n[안전 장치 발동! 🔒] 에이전트가 중대한 작업을 요청했습니다.")
    print(f"👉 도구명: {call.tool_name}")
    print(f"👉 설정값: {call.args}")
    
    def get_input():
        return input("대장님, 승인하시겠습니까? (y/n): ")
        
    response = await asyncio.to_thread(get_input)
    if response.lower().strip() == 'y':
        print("승인되었습니다! 작업을 시작합니다...")
        return True
    else:
        print("거절되었습니다.")
        return False

async def main():
    print("=============================================")
    print("🚀 Looka (루카) 에이전트 구동 중...")
    print("=============================================")
    
    system_instructions = """
    당신은 'Looka(루카)'라는 이름의 궁극의 자동화 디렉터 에이전트입니다.
    당신의 임무는 유튜브 채널 떡상 알고리즘을 분석하여 기획하고, Suno MCP를 활용해 곡을 만들며, CapCut MCP로 영상을 완성하는 것입니다.
    
    [Suno MCP 사용 지침]
    1. 음악 생성 전 필요시 `create_workspace`를 사용해 폴더를 만듭니다.
    2. `generate_music_custom`을 호출할 때 가사, 장르, 제목, 보컬 유무를 명확히 분리하여 전달합니다.
    3. 곡 생성이 완료되면 `download_song` 도구를 호출해 WAV나 Video 포맷으로 다운로드합니다.
    4. 다운로드된 파일 경로는 `C:\\Users\\User\\Documents\\Auto_Pipeline_Workspace` 내에 있습니다. 이 경로를 기억해두었다가 CapCut에 전달하세요.
    """
    
    config = LocalAgentConfig(
        system_instructions=system_instructions,
        capabilities=CapabilitiesConfig(),
        mcp_servers=[
            # 1. Suno MCP (업그레이드 버전)
            McpStdioServer(
                name="suno-mcp",
                command="python",
                args=["server.py"]
            )
            # 추후 CapCut MCP도 여기에 추가 등록 가능
        ],
        policies=[
            allow("download_song"),  # 다운로드는 자동 허용
            ask_user("create_workspace", handler=approval_handler),  # 워크스페이스 생성 승인
            ask_user("generate_music_custom", handler=approval_handler)  # 음악 생성 승인 (크레딧 소모)
        ]
    )
    
    async with Agent(config) as agent:
        print(">> 준비 완료! Looka 에이전트가 가동되었습니다.")
        print(">> 대장님, 떡상할 다음 프로젝트는 무엇인가요?")
        await run_interactive_loop(agent)

if __name__ == "__main__":
    asyncio.run(main())
