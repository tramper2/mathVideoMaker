#!/usr/bin/env python3
"""mathviz.py —— 수학 설명 비디오의 범용 가드레일 + 시각화 헬퍼 (비시각적 모델 대응).

제공 기능:
  A) 기계적 레이아웃 가드레일 (화면 이탈/중첩/깨짐 방지) + 레이아웃 체크 자동 진단 (로그에 [layout] WARN 출력)
  B) 시각 강화 도구 (화면 분위기를 살려줌): 어두운 청색 배경 + 타이틀 듀얼 그라데이션 + 은은한 글로우 효과 + 하이라이트 애니메이션 + 패딩 배경 자막 바 제공.
     with_glow() / emphasize() / flash_on() 등의 헬퍼 제공 —— manim-guide §3.6 가이드라인을 참고해 기계적으로 사용하십시오.

사용법: 이 파일을 구현 씬 소스(scene.py)와 같은 폴더에 두고, scene 클래스 생성 시 SafeScene을 상속받습니다:
    from mathviz import SafeScene, fit_content, frow, with_glow, ZH, C_MAIN, C_ACCENT, C_OK, C_SUB
    class MyScene(SafeScene):
        def construct(self):
            self.add_backdrop()                 # 어두운 청색 배경 + 코너 소프트 라이트 효과 (분위기)
            self.title_bar("제목")              # 그라데이션 타이틀 + 강조 하단 언더라인
            body = VGroup(...).arrange(DOWN)
            fit_content(body)
            self.play(GrowFromCenter(body))     # 부드러운 시작 모션 적용
            self.emphasize(body[0])             # 중요 지점 깜빡임 강조 연출
            self.caption("설명 자막 문구")       # 배경 패딩 박스 자막바 출력
            self.clear_screen()                 # 화면 비우기 (겹침 방지)
"""
import sys
import numpy as np
from manim import *

ZH = "NanumGothic"  # 시스템에 맞는 한글 폰트명 지정

# ---- 풍부한 색상 스키마 (기본 원색보다 은은하고 세련된 톤) ----
C_BG = "#0b1020"        # 어두운 네이비 배경 (순수 검정 대신 깊이감을 유도)
C_MAIN = "#5b9cff"      # 주 색상 파랑
C_ACCENT = "#ffd166"    # 강조 금색
C_OK = "#3ddc97"        # 긍정 초록
C_SUB = "#2dd4bf"       # 보조 청록
C_WARM = "#ff7a5c"      # 따뜻한 코랄
C_PURP = "#b794f6"      # 보라
C_GREY = "#9aa4b2"
GRAD_TITLE = [C_MAIN, C_SUB]      # 타이틀 그라데이션
GRAD_COOL = [C_SUB, C_MAIN]
GRAD_WARM = [C_ACCENT, C_WARM]
PALETTE = [C_MAIN, C_SUB, C_OK, C_ACCENT, C_WARM, C_PURP]

# ---- 안전 구역 설정 (가로 약 14.22, 세로 = 8) ----
SAFE_X, SAFE_Y = 6.8, 3.8
CONTENT_MAX_W, CONTENT_MAX_H = 12.6, 5.0   # 자막 영역 확보를 위해 콘텐츠 최대 세로폭을 약간 제약


def fit_content(mobj, max_w=CONTENT_MAX_W, max_h=CONTENT_MAX_H):
    """콘텐츠 크기를 안전 영역 한계 안으로 스케일 피팅 —— 이탈 방지의 핵심이며 매번 컷 구성 완료 시마다 호출을 강력히 권장합니다."""
    if mobj.width > max_w:
        mobj.scale_to_fit_width(max_w)
    if mobj.height > max_h:
        mobj.scale_to_fit_height(max_h)
    return mobj


def frow(spec, scale=0.8, color=WHITE, font=ZH):
    """아래첨자가 포함된 문자식 조립 (일반 시스템 한글 폰트는 아래첨자 알파벳 'ₙ' 자형이 없어 네모 박스로 깨지므로 VGroup으로 강제 합성).
    spec 인자: 문자열 = 일반 텍스트, 튜플("a","n") = 변수 a 옆 아래첨자 n 합성. 사용법: frow([("S","n"), " = ..."])"""
    parts = []
    for it in spec:
        if isinstance(it, tuple):
            b = Text(it[0], font=font).scale(scale)
            s = Text(it[1], font=font).scale(scale * 0.6)
            s.next_to(b, RIGHT, buff=0.03).align_to(b, DOWN).shift(DOWN * scale * 0.12)
            parts.append(VGroup(b, s))
        else:
            parts.append(Text(it, font=font).scale(scale))
    return VGroup(*parts).arrange(RIGHT, buff=0.12).set_color(color)


def with_glow(mobj, color=None, width=18, opacity=0.18):
    """선이나 도형 외곽에 은은한 글로우(Glow) 효과를 입혀 줍니다: 해당 객체 밑에 더 굵고 반투명한 카피본을 중첩합니다. 반환값: VGroup(글로우 객체, 원본).

    ⚠️ 부속품 고립 방지: 글로우 객체는 원본 객체의 복제본입니다. 반환된 VGroup 그룹 전체를 묶어서 다뤄야 메인 객체와 글로우 효과가 어긋나지 않습니다.
       - always_redraw(lambda: with_glow(g)) 루프 내에서 사용하는 경우: 매 프레임 재구축되므로 안전함.
       - 정적으로 그려두고 이후 컷 전환을 하는 경우: VGroup 그룹에 묶어 한 번에 move/FadeOut 처리하거나 clear_screen()으로 지우십시오.
       안 좋은 예: self.add(with_glow(box)) 실행 후 나중에 box만 이동/제거하면 글로우 복제본이 화면에 그대로 찌꺼기로 남게 됩니다."""
    glow = mobj.copy().set_stroke(color or mobj.get_color(), width=width, opacity=opacity)
    glow.set_fill(opacity=0)
    return VGroup(glow, mobj)


def _ignore(m):
    return getattr(m, "_mv_ignore", False)


def _has_size(m):
    try:
        return len(m.family_members_with_points()) > 0
    except Exception:
        return False


def _bbox(m):
    return (m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1])


def _area(m):
    l, r, b, t = _bbox(m)
    return max(0.0, r - l) * max(0.0, t - b)


def _overlap(a, b):
    al, ar, ab, at = _bbox(a); bl, br, bb, bt = _bbox(b)
    return max(0.0, min(ar, br) - max(al, bl)) * max(0.0, min(at, bt) - max(ab, bb))


def _desc(m):
    return f"Text('{m.text[:14]}')" if getattr(m, "text", None) else type(m).__name__


class SafeScene(Scene):
    ZH = ZH

    def setup(self):
        # 기본 배경색을 어두운 네이비색(C_BG)으로 강제 적용 (검은 화면보다 시각 피로도가 낮고 유려함)
        try:
            self.camera.background_color = C_BG
        except Exception:
            pass
        self._title = None
        self._cap = None
        self._warn_total = 0

    # ---------- 시각 효과: 배경 스킴 ----------
    def add_backdrop(self):
        """어두운 네이비 배경 + 코너 소프트 그라데이션 라이팅 효과 추가. 이 배경 장식 원소는 레이아웃 체크 연산에서 제외됩니다."""
        blobs = VGroup(
            Circle(radius=5).set_fill(C_MAIN, 0.06).set_stroke(width=0).move_to([-5, 3, 0]),
            Circle(radius=5).set_fill(C_PURP, 0.05).set_stroke(width=0).move_to([5.5, -3, 0]),
            Circle(radius=4).set_fill(C_SUB, 0.05).set_stroke(width=0).move_to([5, 3.5, 0]),
        )
        for b in blobs:
            b._mv_ignore = True
        blobs._mv_ignore = True
        self.add(blobs)
        return blobs

    # ---------- 레이아웃 헬퍼 ----------
    def title_bar(self, text, scale=0.72):
        t = Text(text, font=self.ZH, weight=BOLD).scale(scale)
        if t.width > CONTENT_MAX_W:
            t.scale_to_fit_width(CONTENT_MAX_W)
        t.set_color_by_gradient(*GRAD_TITLE)
        underline = Line(t.get_left(), t.get_right(), stroke_width=3).set_color(C_ACCENT)
        underline.next_to(t, DOWN, buff=0.12).set_opacity(0.9)
        grp = VGroup(t, underline).to_edge(UP, buff=0.35)
        if self._title is None:
            self.play(Write(t), GrowFromCenter(underline))
            self._title = grp
        else:
            self.play(Transform(self._title, grp))
        return self._title

    def caption(self, text, scale=0.5, wait=2.0, color=None):
        """배경 박스가 결합된 정돈된 자막 바 출력 (lower-third 형태)."""
        txt = Text(text, font=self.ZH).scale(scale)
        if txt.width > CONTENT_MAX_W - 0.8:
            txt.scale_to_fit_width(CONTENT_MAX_W - 0.8)
        bar = RoundedRectangle(width=txt.width + 0.8, height=txt.height + 0.4,
                               corner_radius=0.14, stroke_width=0).set_fill("#0e1828", 0.72)
        txt.move_to(bar)
        accent = RoundedRectangle(width=0.09, height=txt.height + 0.18, corner_radius=0.04,
                                  stroke_width=0).set_fill(color or C_ACCENT, 1.0)
        accent.move_to(bar.get_left()).shift(RIGHT * 0.18)
        grp = VGroup(bar, accent, txt).to_edge(DOWN, buff=0.6)   # 자막 컷 상향 고정
        if self._cap is None:
            self.play(FadeIn(grp, shift=UP * 0.25))
        else:
            self.play(FadeOut(self._cap, shift=UP * 0.2), FadeIn(grp, shift=UP * 0.25))
        self._cap = grp
        self.wait(wait)
        return grp

    def clear_screen(self, *keep):
        keep = set(keep) | ({self._title} if self._title is not None else set())
        trash = [m for m in self.mobjects if m not in keep and not _ignore(m)]
        if trash:
            self.play(*[FadeOut(m) for m in trash])
        if self._cap not in keep:
            self._cap = None

    # ---------- 모션 라이브러리: 강조 연출 ----------
    def emphasize(self, m, color=None, scale_factor=1.15):
        self.play(Indicate(m, color=color or C_ACCENT, scale_factor=scale_factor))

    def flash_on(self, m, color=None):
        self.play(Circumscribe(m, color=color or C_ACCENT))

    # ---------- 레이아웃 간섭/이탈 자동 검사 (눈으로 보지 않아도 터미널 리포팅) ----------
    def wait(self, *args, **kwargs):
        super().wait(*args, **kwargs)
        self.layout_check()

    def checkpoint(self, label="checkpoint"):
        self.layout_check(label)

    def layout_check(self, label="wait"):
        problems = []
        tops = [m for m in self.mobjects if not _ignore(m) and _has_size(m) and _area(m) > 1e-4]
        for m in tops:
            l, r, b, t = _bbox(m)
            # 안전 구역 이탈 경고 감지
            if r > SAFE_X or l < -SAFE_X or t > SAFE_Y or b < -SAFE_Y:
                problems.append(
                    f"화면이탈: {_desc(m)} x[{l:.1f},{r:.1f}] y[{b:.1f},{t:.1f}] "
                    f"(안전영역 한계 |x|<={SAFE_X} |y|<={SAFE_Y}) → fit_content() 또는 .to_edge() 적용")
        texts = []
        for m in self.mobjects:
            if _ignore(m):
                continue
            for sub in m.get_family():
                if isinstance(sub, (Text, MarkupText)) and _has_size(sub) and _area(sub) >= 0.4:
                    texts.append(sub)
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                mn = min(_area(texts[i]), _area(texts[j]))
                # 중첩 경고 감지
                if mn > 0 and _overlap(texts[i], texts[j]) > 0.6 * mn:
                    problems.append(f"텍스트중첩: {_desc(texts[i])} 와(과) {_desc(texts[j])} 중첩 발생 → clear_screen() 또는 .arrange() 적용")
        if problems:
            self._warn_total += len(problems)
            for p in problems:
                print(f"[layout][{label}] WARN {p}", file=sys.stderr)

    def tear_down(self, *a, **k):
        print(f"[layout] DONE 총 {self._warn_total}개의 레이아웃 문제가 검출되었습니다."
              + (" (수정 조치 후 재렌더링할 것을 권장합니다)" if self._warn_total else " (이상 없음)"), file=sys.stderr)
        try:
            super().tear_down(*a, **k)
        except Exception:
            pass
