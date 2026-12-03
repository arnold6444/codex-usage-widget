"""One-time setup: let the widget keep reading Claude usage after logins expire.

Run from a terminal:

    python setup_claude_token.py           # create and store a token
    python setup_claude_token.py --stored  # store a token you already made
    python setup_claude_token.py --check   # test the stored token
    python setup_claude_token.py --remove  # forget it

It runs the official ``claude setup-token`` (you approve it in the browser),
then reads the token it prints from the clipboard after you copy it (pasting
into the terminal also works). The token is saved in Windows Credential
Manager and is never printed or logged by the widget.
"""

from __future__ import annotations

import getpass
import subprocess
import sys
from typing import Optional

from claude_token_store import (
    LIKELY_FULL_TOKEN_LENGTH,
    delete_token,
    extract_token,
    read_token,
    write_token,
)
from claude_usage_client import ClaudeUsageClient, resolve_claude_command


def _read_clipboard() -> Optional[str]:
    try:
        import tkinter

        root = tkinter.Tk()
        root.withdraw()
        try:
            return root.clipboard_get()
        finally:
            root.destroy()
    except Exception:  # noqa: BLE001 - empty clipboard, no display, no Tk
        return None


def _clear_clipboard() -> None:
    try:
        import tkinter

        root = tkinter.Tk()
        root.withdraw()
        root.clipboard_clear()
        root.update()
        root.destroy()
    except Exception:  # noqa: BLE001 - best effort only
        pass


def _ask_for_token() -> tuple[Optional[str], bool]:
    """Return the token and whether it came from the clipboard."""

    typed = getpass.getpass("     복사했으면 Enter: ")
    token = extract_token(typed)
    if token:
        return token, False
    token = extract_token(_read_clipboard())
    return token, token is not None


def _check() -> int:
    if read_token() is None:
        print("저장된 장기 토큰이 없습니다. `python setup_claude_token.py`로 등록하세요.")
        return 1
    print("저장된 토큰으로 사용량을 조회합니다(짧은 Haiku 한 턴, 10초쯤 걸림)...")
    payload = ClaudeUsageClient()._probe_with_token()
    limits = (payload or {}).get("rate_limits") or {}
    if not limits:
        print("조회 실패: 토큰이 만료됐거나 권한이 없습니다. 다시 등록하세요.")
        return 1
    for key, label in (("five_hour", "5시간"), ("seven_day", "주간")):
        window = limits.get(key) or {}
        used = window.get("utilization")
        if used is not None:
            print(f"  {label}: {used:.0f}% 사용 (남은 {100 - used:.0f}%)")
    print("정상입니다. 위젯이 로그인 만료 때 이 토큰으로 계속 조회합니다.")
    return 0


def main(argv: list[str]) -> int:
    if "--remove" in argv:
        print("삭제했습니다." if delete_token() else "삭제하지 못했습니다.")
        return 0
    if "--check" in argv:
        return _check()

    if "--stored" not in argv:
        print("1/3  claude setup-token 을 실행합니다. 브라우저가 열리면 승인하세요.")
        print("     끝나면 화면에 sk-ant-... 로 시작하는 토큰이 나옵니다.\n")
        try:
            subprocess.run([*resolve_claude_command(), "setup-token"], check=False)
        except (OSError, KeyboardInterrupt) as exc:
            print(f"claude setup-token 실행 실패: {exc}")
            return 1

    print("\n2/3  토큰은 화면에서 두 줄로 나뉘어 보일 수 있습니다.")
    print("     'Your OAuth token' 줄부터 'Store this token' 줄까지 마우스로 넉넉히 드래그해")
    print("     복사(Ctrl+C)한 뒤, 여기서 Enter만 누르세요. 붙여넣지 않아도 됩니다.")
    token, from_clipboard = _ask_for_token()
    if not token:
        print("클립보드에서 sk-ant- 로 시작하는 토큰을 찾지 못했습니다.")
        print("토큰 전체를 다시 복사한 뒤 `python setup_claude_token.py --stored` 로 실행하세요.")
        return 1
    short = len(token) < LIKELY_FULL_TOKEN_LENGTH
    length = len(token)
    if not write_token(token):
        print("Windows 자격 증명 관리자에 저장하지 못했습니다.")
        return 1
    token = ""
    print(f"     저장했습니다 (Windows 자격 증명 관리자, {length}자).")
    if from_clipboard:
        _clear_clipboard()
        print("     토큰이 남지 않게 클립보드를 비웠습니다.")
    if short:
        print("     주의: 토큰이 짧습니다. 두 줄 중 한 줄만 복사됐을 수 있습니다.")

    print("\n3/3  저장한 토큰으로 실제 조회를 확인합니다.")
    result = _check()
    if result != 0:
        # A token that does not work would only make the widget fail later.
        delete_token()
        print("작동하지 않는 토큰이라 지웠습니다. 토큰 전체를 다시 복사한 뒤")
        print("`python setup_claude_token.py --stored` 로 다시 실행하세요.")
    return result


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
