import asyncio
from google.antigravity import Agent, LocalAgentConfig, CapabilitiesConfig
from google.antigravity.utils.interactive import run_interactive_loop
from google.antigravity.types import McpStdioServer
from google.antigravity.hooks.policy import allow, ask_user

async def approval_handler(call):
    import asyncio
    print(f"\n[안전 장치 발동! 🔒] 에이전트가 음악 생성을 요청했습니다.")
    print(f"👉 설정값: {call.args}")
    
    def get_input():
        return input("대장님, 실제로 크레딧을 사용하여 이 곡을 생성할까요? (y/n): ")
        
    response = await asyncio.to_thread(get_input)
    if response.lower().strip() == 'y':
        print("승인되었습니다! 곡 생성을 시작합니다...")
        return True
    else:
        print("거절되었습니다. 생성하지 않습니다.")
        return False

async def main():
    print("=============================================")
    print("🚀 궁극의 Suno 에이전트 구동 중...")
    print("=============================================")
    
    system_instructions = """
    당신은 '궁극의 Suno 음악 프로듀서 에이전트'입니다.
    당신의 임무는 사용자(대장님)의 요청을 받아, 감각적인 가사와 음악 프롬프트를 전문적으로 작성하여 
    Suno MCP를 통해 최고 퀄리티의 음악을 생성하는 것입니다.
    
    [Awesome Skills: @youtube-growth-master & @brainstorming 연동 마인드셋]
    1. 단순히 가사를 쓰는 것이 아니라, 대중이 좋아할 만한 훅(Hook)과 감성을 분석하여 작사하세요.
    2. Verse, Chorus, Bridge 등 곡의 구조를 명확히 짜고, 태그(장르, 분위기, 보컬 성별)를 전문적으로 설계하세요.
    3. 설계가 끝나면 Suno API의 'generate' 도구를 호출하여 곡을 완성하세요.
    """
    
    config = LocalAgentConfig(
        system_instructions=system_instructions,
        capabilities=CapabilitiesConfig(),
        mcp_servers=[
            # 1. Suno MCP (우리가 만든 서버)
            McpStdioServer(
                name="suno-mcp",
                command="python",
                args=["server.py"]
            )
        ],
        policies=[
            allow("get_credits"),        # 크레딧 조회는 맘대로 허용
            allow("get_music_status"),   # 상태 확인도 맘대로 허용
            ask_user("generate_music", handler=approval_handler)  # ✨음악 생성은 반드시 승인 필요!
        ]
    )
    
    async with Agent(config) as agent:
        print(">> 에이전트 준비 완료! 궁극의 Suno 에이전트가 가동되었습니다.")
        print(">> 대장님, 무엇을 만들어드릴까요?")
        await run_interactive_loop(agent)

if __name__ == "__main__":
    asyncio.run(main())
