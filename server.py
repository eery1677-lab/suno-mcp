import os
from mcp.server.fastmcp import FastMCP
from suno_playwright import generate_custom_playwright, create_workspace_playwright, download_media_playwright

# Initialize FastMCP server
mcp = FastMCP("Suno AI")

@mcp.tool()
async def generate_music_custom(lyrics: str = "", style: str = "", title: str = "", instrumental: bool = False, workspace_name: str = "") -> dict:
    """
    Generate a new song using Suno AI Advanced/Custom Mode.
    
    Args:
        lyrics: The lyrics for the song (leave empty if instrumental is True).
        style: Music genres or styles (e.g., 'pop, happy, female vocal').
        title: Title for the song.
        instrumental: Whether to make the track instrumental only (no vocals).
        workspace_name: Optional workspace name to create the song in.
    """
    try:
        result = await generate_custom_playwright(lyrics, style, title, instrumental, workspace_name)
        return result
    except Exception as e:
        return {"status": "error", "message": f"Failed to generate music: {str(e)}"}

@mcp.tool()
async def create_workspace(name: str) -> dict:
    """
    Create a new project workspace folder in Suno.
    
    Args:
        name: The name of the workspace.
    """
    try:
        return await create_workspace_playwright(name)
    except Exception as e:
        return {"status": "error", "message": str(e)}

@mcp.tool()
async def download_song(song_id: str, format_type: str = "wav") -> dict:
    """
    Download a generated song in WAV or Video format.
    
    Args:
        song_id: The ID of the song to download.
        format_type: 'wav' or 'video'
    Returns:
        The local file path of the downloaded file.
    """
    try:
        return await download_media_playwright(song_id, format_type)
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # run mcp server over stdio
    mcp.run()
