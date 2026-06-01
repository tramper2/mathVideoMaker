"""골든 예제: 「재배치/면적법」을 활용한 피타고라스 정리 직접 증명 —— 화면의 움직임 자체가 수학적 추론 과정이 되도록 구성합니다.

이 예제는 다른 AI 모델을 위한 가이드 표준입니다. 훌륭한 수학 설명 비디오란, 단순히 공식과 예쁜 기하 그래픽만 나열하는 것이 아니라,
시청자가 화면만 보고도 '왜 a² + b² = c² 인지' 스스로 납득할 수 있어야 합니다.

증명 논리 (재배치법, LaTeX 미사용):
  크기가 완전히 동일한 두 개의 대정사각형을 그립니다 (두 변의 길이는 각각 a+b로 넓이가 동일).
  각각의 사각형 내부에 동일한 크기의 직각삼각형 4개를 다른 형태로 조립합니다:
    왼쪽 사각형의 배치 → 한 변의 길이가 각각 a, b인 두 정사각형 여백(a², b²)이 남음.
    오른쪽 사각형의 배치 → 한 변의 길이가 c인 한 정사각형 여백(c²)이 남음.
  전체 대정사각형 면적이 동일하고 뺀 4개의 삼각형 면적이 서로 같으므로 ⇒ 남은 여백의 면적은 동일해야 합니다 ⇒ a² + b² = c².

렌더링:
  bash .cursor/skills/math-explainer/scripts/render.sh <이 파일 경로> PythagorasProof s
  bash .cursor/skills/math-explainer/scripts/render.sh <이 파일 경로> PythagorasProof m
"""
from manim import *
import numpy as np

ZH = "NanumGothic"  # 시스템에 맞는 한글 폰트명 지정

A, B = 1.6, 2.4          # 두 직각변 (a와 b의 값을 다르게 주어 a²과 b²의 크기 차이가 시각적으로 보이게 유도)
L = A + B                # 대정사각형 한 변의 길이 = a + b
SQ = 3.2                 # 대정사각형의 화면상 실제 크기 (manim 단위)
U = SQ / L               # 수학 데카르트 좌표 -> 화면 픽셀 좌표 맵핑용 스케일 팩터

# 두 대정사각형의 중심 좌표
cL = np.array([-3.2, -0.3, 0.0])
cR = np.array([3.2, -0.3, 0.0])
oL = cL + LEFT * SQ / 2 + DOWN * SQ / 2   # 왼쪽 사각형의 좌하단 기준점
oR = cR + LEFT * SQ / 2 + DOWN * SQ / 2   # 오른쪽 사각형의 좌하단 기준점


def P(x, y, origin):
    """[0,L]x[0,L] 좌표 범위 내의 포인트를 origin을 기준으로 캔버스 화면 좌표에 매핑"""
    return origin + RIGHT * (x * U) + UP * (y * U)


class PythagorasProof(Scene):
    def construct(self):
        self.cap = None
        self.intro()
        self.build_two_squares()
        self.fill_left()
        self.fill_right()
        self.compare_and_conclude()

    # ---- 자막 제어: 화면 하단 한 줄 자막, 전환 효과 포함 ----
    def say(self, text, wait=2.0):
        new = Text(text, font=ZH).scale(0.5)
        if new.width > 12.6:
            new.scale_to_fit_width(12.6)
        new.to_edge(DOWN, buff=0.35)
        if self.cap is None:
            self.play(FadeIn(new, shift=UP * 0.2))
        else:
            self.play(FadeOut(self.cap, shift=UP * 0.2), FadeIn(new, shift=UP * 0.2))
        self.cap = new
        self.wait(wait)

    # ====== 문제 제기: 변 a, b, c 기호 설명 ======
    def intro(self):
        title = Text("피타고라스 정리: 왜 a² + b² = c² 일까요?", font=ZH, weight=BOLD).scale(0.7).to_edge(UP)
        self.play(Write(title))
        self.title = title

        p0 = np.array([-1.1, -0.5, 0]); p1 = np.array([1.3, -0.5, 0]); p2 = np.array([-1.1, 1.3, 0])
        tri = Polygon(p0, p1, p2, color=WHITE).set_fill(BLUE, 0.35)
        ra = RightAngle(Line(p0, p2), Line(p0, p1), length=0.3, color=YELLOW)
        la = Text("a", font=ZH).scale(0.6).next_to(Line(p0, p2), LEFT, buff=0.15)
        lb = Text("b", font=ZH).scale(0.6).next_to(Line(p0, p1), DOWN, buff=0.15)
        lc = Text("c", font=ZH).scale(0.6).next_to(Line(p1, p2).get_center(), UR, buff=0.05)
        self.play(Create(tri), Create(ra))
        self.play(Write(la), Write(lb), Write(lc))
        self.say("직각삼각형: 두 직각변 a, b와 빗변 c. 이 변들이 왜 a² + b² = c²을 만족하는지 알아봅시다.", 2.4)
        self.play(FadeOut(VGroup(tri, ra, la, lb, lc)))

    # ====== 1단계: 크기가 같은 두 대정사각형 생성 ======
    def build_two_squares(self):
        self.outerL = Polygon(P(0, 0, oL), P(L, 0, oL), P(L, L, oL), P(0, L, oL),
                              color=WHITE, stroke_width=3)
        self.outerR = Polygon(P(0, 0, oR), P(L, 0, oR), P(L, L, oR), P(0, L, oR),
                              color=WHITE, stroke_width=3)
        labL = Text("한 변의 길이 a+b", font=ZH).scale(0.4).next_to(self.outerL, DOWN, buff=0.15)
        labR = Text("한 변의 길이 a+b", font=ZH).scale(0.4).next_to(self.outerR, DOWN, buff=0.15)
        self.play(Create(self.outerL), Create(self.outerR))
        self.play(Write(labL), Write(labR))
        self.side_labels = VGroup(labL, labR)
        self.say("먼저 한 변의 길이가 a+b로 크기가 완전히 같은 두 개의 정사각형을 그립니다. 당연히 면적은 서로 같습니다.", 2.2)

    # ====== 2단계: 왼쪽 배치 → 여백 면적 a² 및 b² 도출 ======
    def fill_left(self):
        triA = VGroup(
            Polygon(P(B, 0, oL), P(L, 0, oL), P(L, B, oL)),
            Polygon(P(B, 0, oL), P(L, B, oL), P(B, B, oL)),
            Polygon(P(0, B, oL), P(B, B, oL), P(0, L, oL)),
            Polygon(P(B, B, oL), P(B, L, oL), P(0, L, oL)),
        ).set_fill(BLUE, 0.6).set_stroke(WHITE, 1.5)
        self.play(LaggedStart(*[GrowFromCenter(t) for t in triA], lag_ratio=0.25))

        self.sq_b = Polygon(P(0, 0, oL), P(B, 0, oL), P(B, B, oL), P(0, B, oL)).set_fill(ORANGE, 0.6).set_stroke(WHITE, 2)
        self.sq_a = Polygon(P(B, B, oL), P(L, B, oL), P(L, L, oL), P(B, L, oL)).set_fill(GREEN, 0.6).set_stroke(WHITE, 2)
        lab_b = Text("b²", font=ZH).scale(0.6).move_to(P(B / 2, B / 2, oL))
        lab_a = Text("a²", font=ZH).scale(0.55).move_to(P((B + L) / 2, (B + L) / 2, oL))
        self.play(FadeIn(self.sq_b), FadeIn(self.sq_a))
        self.play(Write(lab_b), Write(lab_a))
        self.say("왼쪽 사각형에 직각삼각형 4개를 채워 넣으면, 여백으로 면적이 a²인 정사각형과 b²인 정사각형이 남습니다.", 2.4)
        self.leftover_a_b = VGroup(self.sq_a, self.sq_b, lab_a, lab_b)

    # ====== 3단계: 오른쪽 배치 (동일한 삼각형 4개) → 여백 면적 c² 도출 ======
    def fill_right(self):
        triB = VGroup(
            Polygon(P(0, 0, oR), P(B, 0, oR), P(0, A, oR)),
            Polygon(P(L, 0, oR), P(L, B, oR), P(B, 0, oR)),
            Polygon(P(L, L, oR), P(A, L, oR), P(L, B, oR)),
            Polygon(P(0, L, oR), P(0, A, oR), P(A, L, oR)),
        ).set_fill(BLUE, 0.6).set_stroke(WHITE, 1.5)
        self.play(LaggedStart(*[GrowFromCenter(t) for t in triB], lag_ratio=0.25))

        self.sq_c = Polygon(P(B, 0, oR), P(L, B, oR), P(A, L, oR), P(0, A, oR)).set_fill(YELLOW, 0.55).set_stroke(WHITE, 2)
        lab_c = Text("c²", font=ZH).scale(0.7).move_to(P(L / 2, L / 2, oR))
        self.play(FadeIn(self.sq_c))
        self.play(Write(lab_c))
        self.say("동일한 삼각형 4개를 다르게 배치하면, 오른쪽에는 빗변 c를 한 변으로 하는 면적 c²인 정사각형 여백만 남습니다.", 2.6)
        self.leftover_c = VGroup(self.sq_c, lab_c)

    # ====== 4단계: 비교 및 증명 완료 (추론의 핵심, 생략 불가) ======
    def compare_and_conclude(self):
        self.say("핵심 단계: 두 대정사각형의 전체 면적은 같고, 각각 뺀 4개의 삼각형 면적도 완전히 같습니다.", 2.6)
        self.play(Indicate(self.leftover_a_b, color=WHITE, scale_factor=1.08),
                  Indicate(self.leftover_c, color=WHITE, scale_factor=1.08), run_time=2)
        self.say("따라서 남은 여백의 면적도 같아야 합니다. 즉, 왼쪽의 a² + b²은 오른쪽의 c²과 같습니다.", 2.6)

        keep = {self.title}
        self.play(*[FadeOut(m) for m in self.mobjects if m not in keep])
        self.cap = None

        steps = VGroup(
            Text("① 두 대정사각형의 면적은 같습니다 (한 변의 길이 a+b)", font=ZH),
            Text("② 동일한 직각삼각형 4개를 각각 빼줍니다", font=ZH),
            Text("③ 남은 여백의 면적은 서로 같습니다: a² + b² = c²", font=ZH),
        ).scale(0.55).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        self.play(LaggedStart(*[FadeIn(s, shift=RIGHT * 0.3) for s in steps], lag_ratio=0.5))
        self.wait(1.5)

        conclusion = Text("a² + b² = c²", font=ZH, weight=BOLD).scale(1.4).set_color(YELLOW)
        conclusion.next_to(steps, DOWN, buff=0.6)
        box = SurroundingRectangle(conclusion, color=YELLOW, buff=0.25)
        self.play(Write(conclusion), Create(box))
        self.wait(2)
