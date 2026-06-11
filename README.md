# 🎵 Suno MCP (Model Context Protocol) 서버

Suno AI를 완벽하게 제어하고 자동화하기 위한 **FastMCP 기반의 파이썬 서버**입니다.
이 서버를 이용하면 AI 에이전트(예: 루카 에이전트)가 사람의 개입 없이 스스로 작곡하고, 파일을 다운로드하고, 워크스페이스를 관리할 수 있습니다.

## 🚀 주요 기능 (Tools)

1. **`generate_music_custom`**: 가사, 장르, 제목을 입력하여 Suno AI 커스텀 모드로 새로운 노래를 생성합니다. (보컬/인스트루멘탈 선택 가능)
2. **`create_workspace`**: 음악을 정리할 새로운 프로젝트 폴더(Workspace)를 생성합니다.
3. **`download_song`**: 생성된 노래의 ID를 이용해 완성된 곡을 `.wav` 음원 파일이나 `.mp4` 비디오 파일로 다운로드합니다.

## ⚙️ 작동 방식

* **Playwright 연동**: 헤드리스(Headless) 크롬 브라우저를 띄워 사람처럼 자연스럽게 Suno AI 웹사이트를 조종합니다.
* **보안 및 인증 우회 (`suno_auth.py`)**: CDP(Chrome DevTools Protocol)를 활용하여 로그인 세션을 관리하고 접근합니다.
* **Antigravity SDK 완벽 호환 (`suno_agent.py`)**: Antigravity 프레임워크의 `McpStdioServer`와 완벽하게 연동되어, 별도의 번거로운 설정 없이 즉시 AI 에이전트의 무기로 사용할 수 있습니다.

## 🛠️ 설치 및 사용법

1. 패키지 설치:
   ```bash
   pip install -r requirements.txt
   ```
2. MCP 서버 단독 실행:
   ```bash
   python server.py
   ```
3. 에이전트에 연동하기 (Python):
   ```python
   from google.antigravity.types import McpStdioServer
   
   mcp_server = McpStdioServer(
       name="suno-mcp",
       command="python",
       args=["C:/Users/User/Documents/suno-mcp/server.py"]
   )
   ```

## ⚠️ 주의 사항

* 본 서버는 Suno 유료 구독자 환경을 기준으로 설계되었으며, 곡 생성 시 크레딧이 소모됩니다.
* 크레딧 소모를 방지하기 위해 에이전트 연동 시 `generate_music_custom` 도구에 대장님(사용자)의 직접 승인(결재)을 받는 안전 장치를 추가하는 것을 권장합니다.
