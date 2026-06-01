# Manim 레시피 핸드북 (Cookbook)

주제별로 분류된 **즉시 복사하여 사용할 수 있는** Scene 코드 조각들입니다. 사용법: 만들고자 하는 연출과 가장 유사한 레시피를 찾아 `scene.py`에 복사한 뒤, 주제/수치/설명 문구를 자신의 스토리보드 내용에 맞게 수정하십시오.

기본 규칙:
- 수식은 기본적으로 `MathTex`를 사용합니다(LaTeX 설치 필요). **만약 환경에 LaTeX가 설치되어 있지 않다면 `MathTex(r"...")`를 `Text("...", font=ZH)`로 변경하고 유니코드(Unicode) 기호로 작성하십시오.** (manim-guide §4 참고)
- 한글 폰트는 일관되게 변수로 관리합니다: 매 파일 맨 위에 `ZH = "NanumGothic"` (또는 사용하는 OS의 한글 폰트명)을 추가합니다.
- 모든 코드 조각은 파일 상단에 `from manim import *`가 선언되어 있다고 가정합니다.

---

## 0. 범용 헬퍼 함수 (각 Scene 클래스 내부에 복사하여 재사용)

```python
ZH = "NanumGothic"  # 시스템에 맞는 한글 폰트명 지정

class _Helpers(Scene):
    def title_bar(self, text):
        t = Text(text, font=ZH).scale(0.8).to_edge(UP)
        self.play(Write(t))
        return t

    def clear_screen(self, *keep):
        trash = [m for m in self.mobjects if m not in keep]
        if trash:
            self.play(*[FadeOut(m) for m in trash])
```
(실제 사용 시에는 이 두 메서드를 상속받지 말고 Scene 클래스 내부에 직접 붙여넣어 사용하십시오.)

---

## 1. 커버 / 타이틀 컷

```python
class Cover(Scene):
    def construct(self):
        ZH = "NanumGothic"
        title = Text("피타고라스 정리", font=ZH, weight=BOLD).scale(1.6)
        subtitle = Text("도형의 면적을 통한 증명", font=ZH).scale(0.7).set_color(GREY_B)
        group = VGroup(title, subtitle).arrange(DOWN, buff=0.4)
        self.play(FadeIn(title, shift=UP*0.5))
        self.play(Write(subtitle))
        self.wait(1)
        self.play(group.animate.scale(0.6).to_edge(UP))  # 타이틀을 화면 상단으로 이동
```

---

## 2. 수식 단계별 유도 (핵심: TransformMatchingTex를 통한 부드러운 변형)

```python
class Derive(Scene):
    def construct(self):
        eq1 = MathTex("(a+b)^2", "=", "a^2 + 2ab + b^2")
        eq2 = MathTex("a^2 + 2ab + b^2", "=", "c^2 + 2ab")  # 예시 수식
        eq1.scale(1.2)
        self.play(Write(eq1))
        self.wait(1)
        eq2.scale(1.2).move_to(eq1)
        self.play(TransformMatchingTex(eq1, eq2))  # 동일한 문자열은 부드럽게 이동하고, 새로운 항은 서서히 나타남
        self.wait(1)
```
수식의 특정 부분만 순차적으로 강조하기: `self.play(Indicate(eq1[2]))` (인덱스를 통해 하위 수식 선택).

LaTeX를 사용하지 않는 버전 (한 줄 텍스트로 작성):
```python
ZH = "NanumGothic"
step1 = Text("(a+b)² = a² + 2ab + b²", font=ZH)
step2 = Text("a² + b² = c²", font=ZH)
VGroup(step1, step2).arrange(DOWN, buff=0.6)
self.play(Write(step1))
self.wait(1)
self.play(FadeIn(step2, shift=UP*0.3))
```

---

## 3. 기하학적 증명: 피타고라스 정리 (면적법, 가장 클래식한 형태)

> ⚠️ 아래 조각은 단순히 "삼각형 변 위에 정사각형을 그리는" 시각적 연출일 뿐, **그 자체로 엄밀한 증명이 되지는 않습니다.** "왜 성립하는가"를 명확하게 보여주는 완벽한 재배치/면적법 증명은 `templates/example_pythagoras_proof.py`를 참조하십시오. 증명 동영상을 만들 때는 반드시 해당 예제를 표준으로 삼아야 합니다 (pedagogy §0 치명적 한계 가이드 참고).

```python
class PythagorasArea(Scene):
    def construct(self):
        ZH = "NanumGothic"
        title = Text("a² + b² = c²", font=ZH).to_edge(UP)
        self.play(Write(title))

        # 직각삼각형 정의
        A, B, C = LEFT*2+DOWN, RIGHT*2+DOWN, LEFT*2+UP
        tri = Polygon(A, B, C, color=WHITE).set_fill(BLUE, 0.3)
        ra = RightAngle(Line(A, C), Line(A, B), length=0.4, color=YELLOW)
        a_lab = Text("a", font=ZH).scale(0.7).next_to(Line(A, C), LEFT)
        b_lab = Text("b", font=ZH).scale(0.7).next_to(Line(A, B), DOWN)
        c_lab = Text("c", font=ZH).scale(0.7).next_to(Line(B, C).get_center(), UR, buff=0.1)
        self.play(Create(tri), Create(ra))
        self.play(*map(Write, [a_lab, b_lab, c_lab]))
        self.wait(1)

        # 두 직각변 위에 각각 정사각형 생성 (Square + 위치 정렬 + 면적 라벨 표시)
        sq_a = Square(side_length=3).set_fill(GREEN, 0.3).next_to(Line(A, C), LEFT, buff=0)
        sq_b = Square(side_length=4).set_fill(ORANGE, 0.3).next_to(Line(A, B), DOWN, buff=0)
        self.play(GrowFromCenter(sq_a))
        self.play(Write(Text("a²", font=ZH).scale(0.7).move_to(sq_a)))
        self.play(GrowFromCenter(sq_b))
        self.play(Write(Text("b²", font=ZH).scale(0.7).move_to(sq_b)))
        self.wait(2)
```
> 팁: 엄밀한 "도형 끼워 맞추기 증명"은 정확한 좌표가 필수적입니다. 임의로 어림짐작해 좌표를 찍지 말고, 먼저 `s` 옵션을 주어 정적 프레임을 뽑아보면서 위치를 정밀하게 조절하십시오.

---

## 4. 함수 그래프 + 미분/접선의 기하학적 의미

> ⚠️ 아래 코드 조각은 `include_numbers=True`와 `get_axis_labels`를 사용하며, **이 기능들은 LaTeX 의존성을 가집니다.** LaTeX가 없는 환경에서는 §11의 LaTeX 미사용 좌표계 작성법을 따라 작성하십시오.

```python
class Tangent(Scene):
    def construct(self):
        ax = Axes(x_range=[-1, 4, 1], y_range=[-1, 9, 2], x_length=8, y_length=5,
                  axis_config={"include_numbers": True}).to_edge(DOWN)
        f = lambda x: x**2
        graph = ax.plot(f, x_range=[-1, 3], color=BLUE)
        self.play(Create(ax), Create(graph))

        x0 = ValueTracker(0.5)
        # 접점 + 접선이 x0의 변화에 따라 실시간으로 재구현됨
        dot = always_redraw(lambda: Dot(ax.c2p(x0.get_value(), f(x0.get_value())), color=YELLOW))
        def tangent_line():
            x = x0.get_value(); slope = 2*x
            return ax.plot(lambda t: f(x) + slope*(t - x), x_range=[x-1.2, x+1.2], color=RED)
        tan = always_redraw(tangent_line)
        self.add(dot, tan)
        self.play(x0.animate.set_value(2.5), run_time=4, rate_func=smooth)
        self.wait(1)
```

---

## 5. 수열 / 극한 (점들이 특정 값에 수렴하는 시각화)

```python
class LimitApproach(Scene):
    def construct(self):
        ax = Axes(x_range=[0, 10, 1], y_range=[0, 2, 1], x_length=9, y_length=4,
                  axis_config={"include_numbers": True}).to_edge(DOWN)
        target = DashedLine(ax.c2p(0, 1), ax.c2p(10, 1), color=YELLOW)
        self.play(Create(ax), Create(target))
        # a_n = 1 - 1/n 점들의 표현
        dots = VGroup(*[Dot(ax.c2p(n, 1 - 1/n), color=BLUE) for n in range(1, 11)])
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.2))
        self.wait(2)
```

---

## 6. 벡터의 덧셈 (평행사변형법 / 꼬리 물기법)

```python
class VectorAdd(Scene):
    def construct(self):
        plane = NumberPlane(x_range=[-1, 6], y_range=[-1, 5]).add_coordinates()
        v1 = Arrow(plane.c2p(0, 0), plane.c2p(3, 1), buff=0, color=BLUE)
        v2 = Arrow(plane.c2p(0, 0), plane.c2p(1, 3), buff=0, color=GREEN)
        self.play(Create(plane))
        self.play(GrowArrow(v1), GrowArrow(v2))
        # v2 벡터를 v1의 종점으로 평행 이동시키고 합벡터를 묘사
        v2b = Arrow(plane.c2p(3, 1), plane.c2p(4, 4), buff=0, color=GREEN)
        vsum = Arrow(plane.c2p(0, 0), plane.c2p(4, 4), buff=0, color=YELLOW)
        self.play(TransformFromCopy(v2, v2b))
        self.play(GrowArrow(vsum))
        self.wait(1)
```

---

## 7. 확률 / 막대그래프 (Bar Chart)

```python
class Bars(Scene):
    def construct(self):
        ZH = "NanumGothic"
        chart = BarChart(values=[3, 7, 5, 9, 4], bar_names=["1", "2", "3", "4", "5"],
                         y_range=[0, 10, 2], x_length=8, y_length=4.5)
        self.play(Create(chart))
        self.play(Write(Text("주사위 눈의 빈도수", font=ZH).scale(0.7).to_edge(UP)))
        # 데이터 업데이트 연출
        self.play(chart.animate.change_bar_values([5, 5, 5, 5, 6]))
        self.wait(1)
```

---

## 8. 수직선 / 구간 / 부등식

```python
class NumberLineDemo(Scene):
    def construct(self):
        nl = NumberLine(x_range=[-5, 5, 1], length=10, include_numbers=True)
        self.play(Create(nl))
        a, b = nl.n2p(-2), nl.n2p(3)   # 수치값에 해당하는 좌표 추출
        seg = Line(a, b, color=YELLOW, stroke_width=8)
        self.play(Create(seg))
        self.play(FadeIn(Dot(a, color=RED)), FadeIn(Dot(b, color=RED)))
        self.wait(1)
```

---

## 9. 원과 원주율 (원주 길이 측정 / 회전 연출)

```python
class CirclePi(Scene):
    def construct(self):
        circle = Circle(radius=2, color=BLUE)
        radius = Line(circle.get_center(), circle.point_at_angle(0), color=YELLOW)
        self.play(Create(circle), Create(radius))
        self.play(Rotate(radius, angle=TAU, about_point=circle.get_center()), run_time=3)
        self.wait(1)
```

---

## 10. 엔딩 / 요약 컷

```python
class Outro(Scene):
    def construct(self):
        ZH = "NanumGothic"
        points = VGroup(
            Text("• 직각삼각형의 세 변은 a² + b² = c²을 만족합니다.", font=ZH),
            Text("• 기하학적인 조각 맞추기로 직관적 증명이 가능합니다.", font=ZH),
            Text("• 역(逆) 정리로 세 변의 길이에서 직각삼각형 유무를 판별합니다.", font=ZH),
        ).scale(0.6).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        self.play(LaggedStart(*[FadeIn(p, shift=RIGHT*0.3) for p in points], lag_ratio=0.4))
        self.wait(2)
        self.play(points.animate.set_opacity(0.3))
        thanks = Text("시청해 주셔서 감사합니다", font=ZH).scale(1.2)
        self.play(FadeIn(thanks, scale=1.2))
        self.wait(2)
```

---

## 11. LaTeX 미사용 좌표계 + 동적 곡선 연출 (매개변수 슬라이드 피드백, ValueTracker)

"특정 매개변수가 바뀜에 따라 그래프 곡선이 어떻게 움직이는가"를 설명하는 모범 연출입니다. 핵심 규칙: **좌표축 수치/축 라벨/실시간 변수 텍스트는 모두 Text 객체로 생성**하고, 렌더링 부하를 줄이기 위해 곡선 영역은 채우기(fill) 없이 테두리선(stroke)만 설정하며, `always_redraw`를 사용해 매개변수의 움직임을 부드럽게 추종하게 만듭니다. 또한 그래프가 좌표계 바깥으로 삐져나가지 않도록 x축의 연산 한계 범위를 동적으로 클리핑 처리합니다.

```python
ZH = "NanumGothic"

def x_bound(n, head_up=7.4, head_down=5.4):  # 곡선이 좌표계 상하단을 벗어나는 것을 억제
    if abs(n) < 1e-3:
        return 3.0
    head = head_up if n > 0 else head_down
    return min(3.0, (head / abs(n)) ** 0.5)

class ParamCurve(Scene):
    def construct(self):
        axes = Axes(x_range=[-3, 3, 1], y_range=[-6, 8, 2], x_length=7.2, y_length=5.4, tips=False)
        xlab = Text("x", font=ZH).scale(0.5).next_to(axes.x_axis.get_end(), DR, buff=0.12)
        ylab = Text("y", font=ZH).scale(0.5).next_to(axes.y_axis.get_end(), UL, buff=0.12)
        ticks = VGroup(*[Text(str(v), font=ZH).scale(0.35).next_to(axes.c2p(v, 0), DOWN, buff=0.12)
                         for v in [-2, -1, 1, 2]],
                       *[Text(str(v), font=ZH).scale(0.35).next_to(axes.c2p(0, v), LEFT, buff=0.12)
                         for v in [-4, -2, 2, 4, 6]])
        self.play(Create(axes), Write(VGroup(xlab, ylab)), FadeIn(ticks))

        n = ValueTracker(1.0)
        base = axes.plot(lambda x: x*x, x_range=[-x_bound(1), x_bound(1), 0.05])
        base.set_stroke(GREY, width=2.5, opacity=0.6).set_fill(opacity=0)   # 윤곽선만 그리고 투명 처리
        graph = always_redraw(lambda: axes.plot(
            lambda x: n.get_value()*x*x,
            x_range=[-x_bound(n.get_value()), x_bound(n.get_value()), 0.05], color=BLUE))
        readout = always_redraw(lambda: Text(f"n = {n.get_value():+.1f}", font=ZH)
                                .scale(0.6).set_color(YELLOW).to_corner(UR))
        self.play(Create(base))
        self.add(graph, readout)
        self.play(n.animate.set_value(3.0), run_time=2.5)     # 폭이 좁아지고 가팔라짐
        self.play(n.animate.set_value(-1.0), run_time=2.5)    # 아래로 볼록하게 뒤집힘
        self.wait(1)
```

매개변수의 직관적인 의미를 시각적으로 연계하여 설명하기 위해, 특정 기준점(예: x=1일 때 y=n인 좌표)에 포인트와 가이드 라인을 중첩해 보여주는 팁:
```python
dot = always_redraw(lambda: Dot(axes.c2p(1, n.get_value()), color=YELLOW))
vline = always_redraw(lambda: DashedLine(axes.c2p(1, 0), axes.c2p(1, n.get_value()), color=YELLOW))
self.add(dot, vline)
```

---

## 12. 여러 컷을 하나의 동영상으로 조립하기

스토리보드의 흐름에 맞춰 여러 컷을 **하나의 단일** Scene 클래스의 `construct` 메서드 내부에 작성하십시오. 컷 사이의 화면 이동은 `self.clear_screen(보존할_원소)` 메서드를 사용하여 연출합니다. 이 방식을 사용하면 나레이션 자막 흐름이 꼬이지 않으며 복잡한 영상 합치기 과정이 필요 없습니다. 뼈대 파일인 `templates/scene_template.py`에 이 정렬 구조가 설계되어 있으므로 해당 코드를 확장하여 활용하십시오.
