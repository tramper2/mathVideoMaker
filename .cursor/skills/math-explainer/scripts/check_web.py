#!/usr/bin/env python3
"""check_web.py —— 대화형 웹 페이지의 비시각적 자동 검사 (동작 결함 방지).

웹 페이지 개발 시 "눈으로 인지하기 어려운" 주요 결함들을 정적으로 검사합니다:
  - 수식 감지용 $ 기호를 사용했으나, KaTeX 라이브러리 미포함 또는 renderMathInElement 미호출 → 수식 렌더링 불가
  - $ / $$ 기호의 짝이 맞지 않음 → 수식 렌더링 불가
  - getElementById('x') 함수가 HTML에 존재하지 않는 ID를 인자로 띰 → 런타임 null 예외 발생
  - <input type=range> 슬라이더가 생성되었으나 input 이벤트 리스너 미할당 / draw 미연계 → 조작 무반응
  - <canvas> 요소 누락 또는 getContext 누락 / draw() 렌더 루프 부재
  - 규격 외 레이아웃 배선 (.wrap 중앙 정렬 부재 / 해설 .explain 영역 뒤에 조작 .stage 영역이 뒤늦게 나오는 경우 등)
  - 인라인 자바스크립트 구문 오류 (Node가 설치된 호스트 환경의 경우 `node --check`로 구문 검사)

사용법:
    python3 check_web.py <index.html>
반환 코드(Exit Code) 0 = FAIL 항목 없음 (WARN 최적화 제안은 포함될 수 있음), 0이 아닌 경우 = 정상 동작을 방해하는 오류 검출.

순수 파이썬 표준 라이브러리를 사용하며, 시스템에 Node가 설치된 경우 추가적인 JS 문법 유효성 진단을 병행합니다.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

GREEN, RED, YEL, RST = "\033[1;32m", "\033[1;31m", "\033[1;33m", "\033[0m"


def strip_blocks(html):
    """去掉 <script>/<style> 内容，得到“可见 HTML”，用于数公式 $ 的配对（避免 JS 的 ${} 干扰）。"""
    s = re.sub(r"<script\b[^>]*>.*?</script>", " ", html, flags=re.S | re.I)
    s = re.sub(r"<style\b[^>]*>.*?</style>", " ", s, flags=re.S | re.I)
    return s


def inline_scripts(html):
    """提取所有内联 <script>（不含 src= 的 CDN 引用）的 JS 文本。"""
    out = []
    for m in re.finditer(r"<script\b([^>]*)>(.*?)</script>", html, flags=re.S | re.I):
        attrs, body = m.group(1), m.group(2)
        if "src=" not in attrs.lower():
            out.append(body)
    return "\n".join(out)


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 check_web.py <index.html>")
        return 2
    path = sys.argv[1]
    html = open(path, encoding="utf-8").read()
    visible = strip_blocks(html)
    js = inline_scripts(html)

    fails, warns, oks = [], [], []

    # ---------- 수식 (KaTeX) ----------
    dd = visible.count("$$")
    single = visible.replace("$$", "").count("$")
    uses_math = dd > 0 or single > 0
    if uses_math:
        if dd % 2 != 0:
            fails.append(f"$$ 블록 수식의 짝이 맞지 않습니다 (검출 수: {dd}개, 짝수여야 함) → 수식이 정상 렌더링되지 않습니다.")
        if single % 2 != 0:
            fails.append(f"$ 인라인 수식의 짝이 맞지 않습니다 ($$ 제거 후 {single}개의 $ 검출, 짝수여야 함) → 수식 달러($) 마크업을 확인해 주십시오.")
        has_css = "katex.min.css" in html
        has_js = "katex.min.js" in html
        has_auto = "auto-render" in html
        has_call = "renderMathInElement" in js or "renderMathInElement" in html
        if not has_css:
            fails.append("수식 마크업($)이 감지되었으나 katex.min.css 파일이 로드되지 않았습니다 → 수식이 정상 렌더링되지 않습니다.")
        if not has_js:
            fails.append("수식 마크업($)이 감지되었으나 katex.min.js 파일이 로드되지 않았습니다 → 수식이 정상 렌더링되지 않습니다.")
        if not has_auto:
            fails.append("수식 마크업($)이 감지되었으나 KaTeX auto-render 스크립트(contrib/auto-render.min.js)가 로드되지 않았습니다.")
        if not has_call:
            fails.append("KaTeX 라이브러리는 로드되었으나 renderMathInElement(...) 함수가 스크립트에서 호출되지 않았습니다 → 수식이 정상 렌더링되지 않습니다.")
        if not fails:
            oks.append("KaTeX 수식 상태: 달러($) 기호 매칭 정상, CDN 포함 완료, renderMathInElement 호출 감지됨")

    # ---------- ID 맵핑 일관성 ----------
    ids = set(re.findall(r'\bid\s*=\s*["\']([^"\']+)["\']', html))
    refs = set(re.findall(r'getElementById\(\s*["\']([^"\']+)["\']\s*\)', js))
    refs |= set(re.findall(r'querySelector(?:All)?\(\s*["\']#([\w\-]+)', js))
    missing = sorted(r for r in refs if r not in ids)
    if missing:
        fails.append(f"JS 스크립트에서 HTML에 존재하지 않는 ID를 호출하고 있습니다: {missing} (getElementById 호출 결과가 null이 되어 스크립트 예외를 발생시킵니다). HTML 내에 정의된 ID 목록: {sorted(ids)}")
    elif refs:
        oks.append(f"ID 호출 일관성 검증 통과 ({len(refs)}개의 참조 ID가 HTML 요소와 1대1 매핑됨)")

    # 클래스명 매칭 검사 (참고 권장, WARN)
    cls_refs = set(re.findall(r'querySelector(?:All)?\(\s*["\']\.([\w\-]+)', js))
    cls_have = set(re.findall(r'class\s*=\s*["\']([^"\']+)["\']', html))
    cls_have = {c for group in cls_have for c in group.split()}
    cls_missing = sorted(c for c in cls_refs if c not in cls_have)
    if cls_missing:
        warns.append(f"JS 스크립트 내 querySelector에서 HTML에 정의되지 않은 클래스명을 호출하고 있습니다: {cls_missing} (오탈자일 가능성이 있습니다)")

    # ---------- Canvas + draw ----------
    has_canvas = bool(re.search(r"<canvas\b", html, re.I))
    uses_ctx = "getContext(" in js
    if uses_ctx and not has_canvas:
        fails.append("JS 스크립트에서 getContext를 호출했으나 HTML 문서 내에 <canvas> 요소가 정의되어 있지 않습니다.")
    if has_canvas:
        draw_defined = bool(re.search(r"function\s+draw\b", js) or re.search(r"\bdraw\s*=\s*(function|\()", js))
        draw_called = bool(re.search(r"\bdraw\s*\(\s*\)", js))
        if not draw_defined:
            warns.append("draw() 함수의 정의를 찾을 수 없습니다 (커스텀 렌더링 함수명을 쓰는 경우 무시 가능)")
        if draw_defined and not draw_called:
            warns.append("draw() 함수가 선언되었으나 스크립트 내부에서 실제로 호출되는 부분을 감지하지 못했습니다. (load/resize 또는 컨트롤러 리스너에서 호출해야 함)")
        if not uses_ctx:
            warns.append("<canvas>는 있으나 JS에서 getContext 호출이 누락되었습니다. 캔버스가 빈 화면으로 렌더링될 수 있습니다.")
        if draw_defined and draw_called and uses_ctx:
            oks.append("Canvas 렌더링 파이프라인 검증 통과 (getContext 감지 + draw 함수 정의 및 호출 확인)")
        # 리사이즈 반응성
        if "addEventListener('resize'" not in js and 'addEventListener("resize"' not in js:
            warns.append("resize 이벤트 리스너가 등록되지 않았습니다. 브라우저 크기 조절 시 화면이 깨지거나 해상도가 저하될 수 있습니다. (resize 핸들러 등록 권장)")

    # ---------- 상호작용 컨트롤러 ----------
    n_range = len(re.findall(r'type\s*=\s*["\']range["\']', html))
    n_buttons = len(re.findall(r"<button\b", html, re.I))
    has_input_listener = bool(re.search(r"""addEventListener\(\s*['"]input['"]""", js))
    has_click_listener = bool(re.search(r"""addEventListener\(\s*['"]click['"]""", js))
    if n_range > 0 and not has_input_listener:
        fails.append(f"HTML에 {n_range}개의 슬라이더(range)가 감지되었으나, JS 스크립트 내에 input 이벤트 리스너가 할당되지 않았습니다 → 슬라이더를 움직여도 반응이 없습니다.")
    if n_buttons > 0 and not has_click_listener:
        warns.append(f"HTML에 {n_buttons}개의 버튼 요소가 감지되었으나, click 이벤트 리스너가 할당되지 않았습니다. (단순 디자인용 버튼인 경우 무시 가능)")
    if n_range + n_buttons == 0:
        warns.append("슬라이더 및 버튼 등의 컨트롤러 요소를 감지하지 못했습니다. 대화형 수학 웹 페이지는 최소한 하나 이상의 작동 가능한 제어 기기를 제공해야 합니다.")
    elif (n_range and has_input_listener) or (n_buttons and has_click_listener):
        oks.append(f"상호작용 조작부 이벤트 바인딩 검증 통과 (range={n_range}개, button={n_buttons}개)")

    # ---------- 레이아웃 가이드라인 (.wrap 컨테이너 및 설명/조작 배치 순서) ----------
    body = re.search(r"<body\b[^>]*>(.*)</body>", html, flags=re.S | re.I)
    body_txt = body.group(1) if body else html
    has_wrap = bool(re.search(r'class\s*=\s*["\'][^"\']*\bwrap\b', body_txt))
    pos_stage = body_txt.find('class="stage"')
    if pos_stage < 0:
        pos_stage = re.search(r'class\s*=\s*["\'][^"\']*\bstage\b', body_txt)
        pos_stage = pos_stage.start() if pos_stage else -1
    pos_explain = body_txt.find('class="explain"')
    if pos_explain < 0:
        m = re.search(r'class\s*=\s*["\'][^"\']*\bexplain\b', body_txt)
        pos_explain = m.start() if m else -1
    if not has_wrap:
        warns.append(".wrap 가로 묶음 컨테이너를 찾을 수 없습니다. (레이아웃 권장 가이드: 단일 열 중앙 정렬, interactive-web-guide §4 참조)")
    if pos_stage >= 0 and pos_explain >= 0 and pos_stage > pos_explain:
        warns.append("조작 영역인 .stage 요소가 설명 영역인 .explain 요소보다 하단에 위치하고 있습니다 → '선 조작, 후 해설' 순서에 맞게 HTML 구조를 변경해 주십시오.")
    # 너비 상한 제약 검증
    if re.search(r"\.stage\b[^{]*\{[^}]*max-width", html) or re.search(r"canvas\b[^{]*\{[^}]*max-width", html):
        oks.append("조작 영역 max-width 너비 제약 설정 감지됨 (중앙 정렬 정돈 레이아웃)")
    else:
        warns.append("조작 영역(.stage 또는 canvas)에 max-width 너비 제약이 빠져 있어 화면 전체를 덮을 위험이 있습니다. (~420–560px로 정돈하는 것을 추천합니다)")

    # ---------- Node 문법 검사 (호환 구문 탐지) ----------
    if shutil.which("node") and js.strip():
        try:
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
                f.write(js)
                tmp = f.name
            r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
            os.unlink(tmp)
            if r.returncode != 0:
                fails.append("인라인 JS 스크립트 구문 에러 검출 (node --check):\n    " + (r.stderr.strip().splitlines() or [""])[0])
            else:
                oks.append("인라인 JS 문법 검사 통과 (node --check)")
        except Exception:
            pass
    else:
        warns.append("호스트 환경에 Node.js가 설치되어 있지 않아 JS 문법 세부 검사를 건너뛰었습니다. (node 설치 권장)")

    # ---------- 결과 집계 출력 ----------
    for o in oks:
        print(f"{GREEN}[ ok ]{RST} {o}")
    for w in warns:
        print(f"{YEL}[warn]{RST} {w}")
    for fL in fails:
        print(f"{RED}[FAIL]{RST} {fL}")
    print()
    if fails:
        print(f"{RED}[FAIL]{RST} 정상 구동을 방해하는 치명적 오류가 {len(fails)}개 검출되었습니다. 수정 후 재진단하십시오.")
        return 1
    print(f"{GREEN}[PASS]{RST} 치명적인 유효성 결함이 검출되지 않았습니다." + (f" (권장 개선 사항 {len(warns)}개 존재)" if warns else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
