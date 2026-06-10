import asyncio
import sys
from server import mcp

async def test_mcp():
    print("🚀 Suno MCP 서버 로컬 테스트 시작")
    
    try:
        print("\n1. 음악 생성 도구(generate_music) 테스트 중...")
        result = await mcp.call_tool(
            "generate_music",
            {
                "prompt": "은혜롭고 감동적인 한국어 CCM (기독교 음악)",
                "tags": "ccm, worship, emotional, acoustic guitar, vocal",
                "make_instrumental": False
            }
        )
        print("음악 생성 결과:")
        print(result)

    except Exception as e:
        print(f"\n❌ 에러 발생: {e}", file=sys.stderr)

if __name__ == "__main__":
    asyncio.run(test_mcp())
