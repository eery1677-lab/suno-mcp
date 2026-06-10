import os
from mcp.server.fastmcp import FastMCP
from suno_playwright import generate_music_playwright

# Initialize FastMCP server
mcp = FastMCP("Suno AI")

@mcp.tool()
async def generate_music(prompt: str, make_instrumental: bool = False, tags: str = "", title: str = "") -> dict:
    """
    Generate a new song using Suno AI based on a text prompt.
    
    Args:
        prompt: The lyrics or description for the music.
        make_instrumental: Whether to make the track instrumental only (no vocals).
        tags: Music genres or styles (e.g., 'pop, happy, female vocal').
        title: Optional title for the song.
    """
    try:
        # Playwright 엔진을 사용해 음악 생성 (가사, 태그 등을 prompt에 합침)
        full_prompt = prompt
        if tags:
            full_prompt += f" [Tags: {tags}]"
        
        result = await generate_music_playwright(full_prompt)
        return result
    except Exception as e:
        return {"status": "error", "message": f"Failed to generate music: {str(e)}"}

if __name__ == "__main__":
    # run mcp server over stdio
    mcp.run()
