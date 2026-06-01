#!/usr/bin/env python3
"""환경 진단: manim / ffmpeg 사용 가능 여부를 확인하고, LaTeX 사용 가능 여부를 리포트합니다.

사용법:
    python3 check_env.py

반환 코드(Exit Code) 0 = 동영상 렌더링에 필요한 핵심 컴포넌트(manim + ffmpeg)가 모두 준비되었습니다.
LaTeX는 필수 조건이 아닙니다. LaTeX가 없으면 Text 클래스를 사용해 수식을 작성하십시오.
"""
import os
import shutil
import sys

# setup_manim.sh에 의해 생성된 venv가 존재하고 현재 해당 venv의 인터프리터로 실행 중이 아닌 경우,
# 자동으로 venv의 인터프리터로 재실행하여 manim 임포트가 가능하도록 합니다 (그렇지 않으면 시스템 python에서 manim 미설치로 오보할 수 있음).
_VENV = os.environ.get("MANIM_VENV", os.path.expanduser("~/.cache/manim-explainer-venv"))
_VENV_PY = os.path.join(_VENV, "bin", "python")
if (
    os.path.exists(_VENV_PY)
    and os.path.realpath(sys.executable) != os.path.realpath(_VENV_PY)
    and os.environ.get("_MANIM_CHECK_REEXEC") != "1"
):
    os.environ["_MANIM_CHECK_REEXEC"] = "1"
    os.execv(_VENV_PY, [_VENV_PY, os.path.abspath(__file__)])

GREEN, RED, YEL, RST = "\033[1;32m", "\033[1;31m", "\033[1;33m", "\033[0m"


def line(tag_color, tag, msg):
    print(f"{tag_color}[{tag}]{RST} {msg}")


def main() -> int:
    core_ok = True

    # manim
    try:
        import manim  # noqa
        line(GREEN, " ok ", f"manim {manim.__version__}")
    except Exception as e:  # noqa
        core_ok = False
        line(RED, "FAIL", f"manim을 임포트할 수 없습니다: {e}")
        line(YEL, "fix ", "setup_manim.sh를 실행하거나 활성화된 가상환경에서 pip install manim을 수행하십시오.")

    # ffmpeg
    if shutil.which("ffmpeg"):
        line(GREEN, " ok ", "ffmpeg가 설치되어 있습니다.")
    else:
        core_ok = False
        line(RED, "FAIL", "ffmpeg를 찾을 수 없습니다 (동영상 합성에 필수적입니다)")
        line(YEL, "fix ", "mac: brew install ffmpeg ; linux: apt-get install ffmpeg")

    # LaTeX（선택 사항）
    if shutil.which("latex"):
        line(GREEN, " ok ", "LaTeX 사용 가능 → MathTex / Tex 클래스를 사용할 수 있습니다.")
    else:
        line(YEL, "warn", "LaTeX를 찾을 수 없음(선택 사항) → 수식 작성 시 Text + Unicode를 사용하십시오 (manim-guide 참조)")

    # 한글 폰트 안내 (macOS 대표 폰트 탐색 중심, 강제 아님)
    print()
    print("한글 폰트 안내: Text에 한글을 표시하려면 한글을 지원하는 폰트를 지정해야 합니다. 예: macOS의 경우 font=\"PingFang SC\" 또는 NanumGothic 등.")

    print()
    if core_ok:
        line(GREEN, "PASS", "핵심 환경이 준비되었습니다. 동영상 렌더링을 시작할 수 있습니다.")
        return 0
    line(RED, "STOP", "핵심 환경이 불완전합니다. 위의 FAIL 항목을 먼저 해결하십시오.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
