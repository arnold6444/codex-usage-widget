# codex-usage-widget — 에이전트 운영 규칙

Codex CLI·Claude CLI 사용량 잔여(`CX 주` / `CL 5h` / `CL 주`)를 작업 표시줄 위에 띄우는 Windows tkinter HUD. **2026-12-10부터 사용 중지**(Orca로 대체, 예약 작업 Disabled, 시작 바로가기는 설치 폴더에 `.startup-backup.lnk`로 백업). 사용법·표시 기준·문제 해결은 `README.md`, 요구사항과 원인 분석은 `PLAN.md`(날짜별 `Requirement Delta`가 쌓이고 뒤의 delta가 앞의 결정을 대체한다). 설치본은 `%LOCALAPPDATA%\Programs\CodexUsageWidget`의 `.py`를 Python 3.11 `pythonw.exe`로 돌린다(EXE 아님, `dist\`는 구버전).

## 변경 금지 계약
- 인증 파일(`auth.json`, `.credentials.json`, access token)을 직접 읽지 않는다. 인증·네트워크는 `codex app-server`와 `claude` CLI가 맡는다
- Claude 장기 토큰은 Windows 자격 증명 관리자 `CodexUsageWidget/ClaudeOAuthToken`에만 두고 `claude` 자식 프로세스 환경 변수(`CLAUDE_CODE_OAUTH_TOKEN`)로만 넘긴다. 명령줄·로그·화면에 내지 않는다
- 런타임은 Python 표준 라이브러리만 쓴다(PyInstaller는 EXE 빌드용)
- 표시 값은 남은 비율: Codex `100 - usedPercent`, Claude `100 - utilization`(0~100). 이 의미와 색 임계값을 바꾸지 않는다
- Codex는 기본 `rateLimits` 또는 `limitId == codex`의 `windowDurationMins == 10080` 하나만 쓴다. 300분·모델 전용 항목은 무시하고, 기본 주간 출처가 불분명하면 `—`
- 세 열은 항상 표시한다. 출처별 폴러는 독립 스레드라 한쪽 실패가 다른 열을 비우거나 멈추면 안 된다. 오래 실패한 값(Codex 5분, Claude 15분)은 지우지 않고 회색으로 둔다
- Claude는 무료 `get_usage`가 기본 경로다. Haiku 한 단어 턴(시스템 프롬프트 교체, 도구·MCP 없음, 세션 저장 안 함) 대체 조회는 429 제한·로그인 만료 때만 쓴다. 조회는 `--setting-sources local`로 돌려 사용자 hook을 실행하지 않는다
- `%LOCALAPPDATA%\CodexUsageWidget\`의 `settings.json`·`last_snapshot.json`·`widget.log`에 계정 ID·토큰·원본 응답을 저장하지 않는다
- 백그라운드 실행(supervisor·폴링)은 CMD/PowerShell 창을 띄우지 않는다. 관리자 권한, 시스템 전역 자동 실행, Explorer·레지스트리·작업 표시줄 설정 변경은 쓰지 않는다
- 한도 임계 알림은 기본 꺼짐(`alerts_enabled=True`로만 켠다)
- 창 안정화 수정을 되돌리지 않는다: `enable_dpi_awareness()`는 `tk.Tk()` 전에, HWND는 매 틱 Tk `wm frame`으로 새로 얻고(캐시 금지), z-order 재삽입은 `WindowFromPoint`로 가려진 것을 확인했을 때만
- 사용 중지 상태라 예약 작업 활성화·시작 바로가기 복원·설치 폴더 배포는 사용자가 요청할 때만 한다

## 보고 규칙
- 표시 관련 변경은 시작 바로가기만 보지 말고 실제 화면 표시와 프로세스 종료 후 자동 복구까지 확인해서 적는다
- 새 요구·원인 분석은 `PLAN.md` 끝에 `## Requirement Delta (YYYY-MM-DD, 주제)`로 더한다. 틀린 기록은 지우지 않고 `Correction (날짜)` 줄을 덧붙인다
- 커밋 메시지는 영어 명령형 한 줄 제목. 작업 브랜치(`fix/…`, `feat/…`, `docs/…`) → PR → merge commit으로 `main`에 들인다
- push는 `gh auth switch -u arnold6444` 뒤에만 된다(기본 활성 계정은 403). 끝나면 원래 계정으로 되돌린다

## 빌드·테스트 명령
```powershell
python -m unittest discover -v
python -m compileall -q .
python codex_usage_widget.py                                     # 소스 실행 (Python 3.10+, 설치본은 3.11)
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1         # 실행 중 위젯을 먼저 닫는다. .venv311 → py -3.11 → python 순으로 찾는다
powershell -ExecutionPolicy Bypass -File .\install_startup.ps1   # 예약 작업·시작 바로가기 등록(-Remove 로 해제). 사용 중지 중이라 요청 시에만
```
