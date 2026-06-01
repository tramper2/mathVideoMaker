#!/usr/bin/env python3
"""check_text.py —— 폰트 글자 검사 (네모 □ 깨짐 방지, 시각 정보 없이 작동).

많은 폰트(특히 한글/중문 폰트)는 특정 유니코드 문자의 글꼴 데이터를 누락하고 있어 렌더링 시 네모 박스(□)로 깨집니다. 가장 빈번한 현상:
아랫첨자 영문자 ₙ(U+2099), ₖ, ᵢ 등이 폰트(예: PingFang SC, 일부 한글 폰트)에 내장되어 있지 않아 aₙ/Sₙ이 a□/S□로 변환됩니다
(단, 아랫첨자 숫자 ₁₂₅ 등은 갖추어져 있으므로 a₁/a₅ 등은 정상 출력됩니다).

본 스크립트는 scene.py 파일에서 사용된 모든 Text(...) / frow(...) 인수 문자열을 정적으로 파싱하여,
실제 씬 코드에서 선언된 폰트명(ZH 변수 또는 font= 인자 자동 탐지 후 fc-match 명령으로 마님이 가져갈 폰트 파일 매핑)의 유니코드 지원 테이블을 순회 대조합니다.
글꼴 데이터가 누락된 글자들을 찾아 터미널에 요약 출력해 주므로 눈으로 화면을 보지 않아도 박스 깨짐 현상의 사전 검증이 가능합니다.

사용법:
    python3 check_text.py <scene.py> [폰트명 또는 폰트 파일 경로]
두 번째 인자가 생략된 경우: 소스코드 내에서 사용된 폰트명(ZH 변수 기본값 등)을 자동 감지하고 fc-match로 추적해 분석합니다.

의존성: fontTools 패키지가 설치되어 있어야 합니다 (setup_manim.sh에 포함됨).
"""
import ast
import os
import shutil
import subprocess
import sys
from collections import Counter

GREEN, RED, YEL, RST = "\033[1;32m", "\033[1;31m", "\033[1;33m", "\033[0m"

FONT_CANDIDATES = [
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
]


def collect_strings(tree):
    out = []

    def add(s):
        if isinstance(s, str) and s.strip():
            out.append(s)

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        fn = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
        if fn in ("Text", "MarkupText") and node.args:
            if isinstance(node.args[0], ast.Constant):
                add(node.args[0].value)
        elif fn == "frow" and node.args and isinstance(node.args[0], (ast.List, ast.Tuple)):
            for el in node.args[0].elts:
                if isinstance(el, ast.Constant):
                    add(el.value)
                elif isinstance(el, ast.Tuple):
                    for e in el.elts:
                        if isinstance(e, ast.Constant):
                            add(e.value)
    return out


def detect_font_name(tree, default="NanumGothic"):
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            for kw in node.keywords:
                if kw.arg == "font" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
                    names.append(kw.value.value)
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id in ("ZH", "ZH_FONT", "FONT"):
                    names.append(node.value.value)
    return Counter(names).most_common(1)[0][0] if names else default


def resolve_font_file(name_or_path):
    # 파일 절대 경로가 직접 주어진 경우
    if os.path.exists(name_or_path) and os.path.isfile(name_or_path):
        return name_or_path, name_or_path
    # fc-match 명령 (manim/Pango 폰트 매칭 메커니즘과 유사)
    if shutil.which("fc-match"):
        try:
            f = subprocess.check_output(["fc-match", "-f", "%{file}", name_or_path], text=True).strip()
            fam = subprocess.check_output(["fc-match", "-f", "%{family}", name_or_path], text=True).strip()
            if f and os.path.exists(f):
                return f, fam
        except Exception:
            pass
    # matplotlib 사용
    try:
        from matplotlib import font_manager
        f = font_manager.findfont(name_or_path, fallback_to_default=False)
        if f and os.path.exists(f):
            return f, name_or_path
    except Exception:
        pass
    # 대체 후보 폰트
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p, p
    return None, None


def supported_codepoints(font_path):
    from fontTools.ttLib import TTFont, TTCollection
    cps = set()
    fonts = list(TTCollection(font_path).fonts) if font_path.lower().endswith(".ttc") else [TTFont(font_path, fontNumber=0)]
    for f in fonts:
        try:
            for table in f["cmap"].tables:
                cps |= set(table.cmap.keys())
        except Exception:
            pass
    return cps


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 check_text.py <scene.py> [폰트명 또는 폰트 파일 경로]")
        return 2
    scene = sys.argv[1]
    tree = ast.parse(open(scene, encoding="utf-8").read())

    name = sys.argv[2] if len(sys.argv) > 2 else detect_font_name(tree)
    font_path, fam = resolve_font_file(name)
    if not font_path:
        print(f"{RED}[FAIL]{RST} 폰트 '{name}'에 대응하는 폰트 파일을 찾을 수 없습니다. 두 번째 인자로 폰트 파일 절대 경로를 전달해 주십시오.")
        return 2
    try:
        cps = supported_codepoints(font_path)
    except ImportError:
        print(f"{RED}[FAIL]{RST} fontTools 라이브러리가 필요합니다: uv pip install fonttools (또는 pip install fonttools)")
        return 2

    strings = collect_strings(tree)
    ignore = set(" \t\n\u200b")
    bad = {}
    for s in strings:
        miss = [c for c in s if ord(c) not in cps and c not in ignore]
        if miss:
            bad[s] = sorted(set(miss))

    print(f"감지된 폰트명: {name}  →  매핑 파일 경로: {font_path}")
    if fam and fam != font_path:
        print(f"실제 폰트 패밀리(Family): {fam}")
    print(f"스캔된 텍스트 수: {len(strings)}개")
    if not bad:
        print(f"{GREEN}[PASS]{RST} 모든 문자 데이터가 폰트 파일 내에 존재합니다. 네모(□) 박스 깨짐 현상이 발생하지 않습니다.")
        return 0
    print(f"{RED}[FAIL]{RST} 다음 텍스트가 폰트에 누락된 문자 데이터를 포함하고 있습니다 (렌더링 시 네모 □로 깨집니다):")
    for s, miss in bad.items():
        shown = " ".join(f"'{c}'(U+{ord(c):04X})" for c in miss)
        print(f"  · 텍스트 '{s}' 내 누락 글자: {shown}")
    print(f"{YEL}해결 방법{RST}: 아래첨자 알파벳(ₙ 등) → 문구를 변형해 우회 / mathviz.frow()를 사용해 하위 첨자 강제 조립 / LaTeX를 세팅해 MathTex 사용; "
          "그 외 글자 누락 → 문구 변경 또는 해당 문자를 지원하는 폰트로 교체.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
