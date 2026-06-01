# Manim 실무 가이드 (Community v0.20+ 기반)

동영상 코드를 작성하기 전에 이 문서를 필독하십시오. 이 가이드는 "비시각적 에이전트 및 초보 개발자가 가장 자주 실수하는 부분"을 집중적으로 다룹니다. 구현 중 불확실한 점이 생기면 언제든지 이 문서로 돌아와 확인하십시오.

---

## 1. 핵심 개념 (30초 요약)

- 하나의 **동영상 = 하나의 `Scene` 클래스 상속 정의**이며, 모든 애니메이션 로직은 `construct(self)` 메서드 내부에 구현합니다.
- **Mobject** (수학 객체) = 화면에 그려지는 원소들: `Circle`, `Square`, `Text`, `MathTex`, `Axes`, `Line` 등.
- **Animation** (애니메이션) = Mobject를 움직이게 하는 연출: `Create`, `Write`, `FadeIn/Out`, `Transform` 등.
- 3대 핵심 메서드:
  - `self.add(mobj)`: 애니메이션 없이 화면에 즉시 배치합니다.
  - `self.play(Anim(...), run_time=2)`: 애니메이션을 실행합니다.
  - `self.wait(t)`: t초 동안 화면을 멈춥니다. **(시청자가 자막과 수식을 읽을 수 있는 시간이므로 절대 인색하게 설정하지 마십시오.)**

최소 실행 예제:
```python
from manim import *

class Demo(Scene):
    def construct(self):
        c = Circle(color=BLUE).set_fill(BLUE, opacity=0.5)
        self.play(Create(c))
        self.wait(1)
```
렌더링: `bash render.sh demo.py Demo s` (정적 프레임 먼저 확인) → `... Demo m` (동영상 렌더링).

---

## 2. 필수 API 빠른 검색

**도형 (Shapes)**: `Circle, Square, Rectangle, Triangle, RegularPolygon(n), Line(a,b), Arrow(a,b), DoubleArrow, Dot(point), Polygon(*pts), Ellipse, Arc, Angle(l1,l2), RightAngle(l1,l2)`

**텍스트 및 수식**: `Text("한글 문구", font="NanumGothic")`, `MathTex(r"a^2+b^2=c^2")` (LaTeX 필수), `Tex(r"...")` (LaTeX 필수), `MarkupText` (서식 텍스트).

**좌표계/함수**: `Axes`, `NumberPlane`, `NumberLine`, `ThreeDAxes`. 함수 그래프 묘사 시 `axes.plot(lambda x: x**2)` 사용.

**정렬 및 배치**: `VGroup(a, b, c)`, `.arrange(DOWN, buff=0.4)`, `Brace(mobj, DOWN)`.

**색상 기본값**: `BLUE, RED, GREEN, YELLOW, ORANGE, PURPLE, PINK, TEAL, GOLD, MAROON, WHITE, GREY, BLACK`. `BLUE_A..BLUE_E` 등 단계별 명도 지원. 색상 적용: `mobj.set_color(RED)`, `mobj.set_fill(RED, opacity=0.6)`, `mobj.set_stroke(WHITE, width=2)`.

**자주 쓰이는 애니메이션**:
- 나타나기: `Create` (윤곽선 그리기), `Write` (텍스트/수식 필기 연출), `FadeIn`, `GrowFromCenter`, `DrawBorderThenFill`, `SpiralIn`.
- 사라지기: `FadeOut`, `Uncreate`, `Unwrite`.
- 형태 변환: `Transform(a, b)` (a가 b의 형태와 속성으로 변경됨), `ReplacementTransform(a, b)` (a를 메모리에서 제거하고 b로 교체), `TransformMatchingTex` (수식 요소간 자동 정렬 변환).
- 이동/강조: `mobj.animate.shift(RIGHT)`, `Rotate(mobj, PI/4)`, `Indicate` (펄스 강조), `Circumscribe` (외곽선 띠 강조), `Flash`, `Wiggle`, `FocusOn`.
- 동시 재생: `self.play(Create(a), FadeIn(b))`. 순차적 시작 연출: `LaggedStart(*anims, lag_ratio=0.2)`.

**`.animate` 구문**: 객체의 특정 변경 함수를 즉시 애니메이션으로 감쌉니다. 예: `self.play(sq.animate.shift(UP).set_color(RED))`. 주의사항: 객체를 180도 회전할 때 `.animate`를 쓰면 회전하지 않는 것처럼 보일 수 있습니다 (시작과 끝이 동일하므로 중간 경로 생략 현상). 이 경우는 `Rotate(sq, PI)`를 사용하십시오.

---

## 3. 레이아웃 및 겹침 방지 규칙 (매우 중요)

화면 좌표계: 중심이 원점 `ORIGIN=[0,0,0]`입니다. 주요 방향 상수 `UP/DOWN/LEFT/RIGHT/UL/UR/DL/DR`를 사용합니다. 기본 해상도의 화면 폭은 약 14.2 단위, 높이는 8 단위입니다. `config.frame_width ≈ 14.2, frame_height = 8`.

**핵심 규칙:**
1. **지식 포인트가 전환될 때는 화면을 깨끗이 비우십시오.** 더 이상 사용하지 않는 요소를 지우는 헬퍼 메서드를 각 씬에 작성해 둡니다:
```python
def clear_screen(self, *keep):
    trash = [m for m in self.mobjects if m not in keep]
    if trash:
        self.play(*[FadeOut(m) for m in trash])
```
2. **타이틀(제목)은 항상 상단 고정**: `title.to_edge(UP)`를 적용하고 본문이 이 영역을 침범하지 않게 관리합니다.
3. **상대적 위치 지정 사용 (절대 좌표 지양)**: `b.next_to(a, RIGHT, buff=0.5)`, `b.to_edge(DOWN)`, `b.move_to(a)`, `group.arrange(DOWN, buff=0.4)`.
4. **여러 객체 배치 시 `VGroup().arrange()`로 자동 정렬**하고, 수동으로 `shift` 값을 누적하여 계산하지 마십시오.
5. **화면 밖 이탈이 우려되는 요소는 크기를 축소 피팅**: `mobj.scale_to_fit_width(12)`, `scale_to_fit_height(6)` 또는 `mobj.scale(0.8)`. 그룹 전체에도 적용 가능: `VGroup(...).scale(0.7)`.
6. **텍스트나 수식이 너무 길어지지 않게 관리**: 화면 폭을 넘어서면 `.scale()`을 줄이거나 `VGroup`을 사용해 여러 줄로 줄바꿈 처리하십시오.
7. **개발 시 각 프레임마다 정적 렌더링 자가 검토 수행** (`render.sh ... s` 실행)하여 겹침이나 화면 이탈이 없는지 텍스트 로그 및 이미지로 확인하십시오.

올바른 정렬 예시:
```python
title = Text("피타고라스 정리", font="NanumGothic").to_edge(UP)
formula = MathTex(r"a^2 + b^2 = c^2").scale(1.2)
note = Text("직각삼각형의 두 직각변의 제곱의 합은 빗변의 제곱과 같다", font="NanumGothic").scale(0.5)
body = VGroup(formula, note).arrange(DOWN, buff=0.5).next_to(title, DOWN, buff=0.8)
self.play(Write(title))
self.play(Write(formula))
self.play(FadeIn(note))
```

---

## 3.5 시각 능력이 없으신가요? "눈으로 확인"하는 대신 「제약 사항 + 텍스트 정적 확인」 사용하기 (중요)

렌더링된 비디오 화면을 직접 보지 못하는 경우에도 아래 3단계 규칙을 통해 이탈이나 중첩이 없는 완벽한 영상을 텍스트 피드백만으로 제작할 수 있습니다:

**① 기계적 자동 정렬 구조화 — `templates/mathviz.py` 의 `SafeScene` 사용:**
```python
from mathviz import SafeScene, fit_content, frow, ZH
class MyScene(SafeScene):
    def construct(self):
        self.title_bar("제목")                 # 안전 상단 구역에 자동 배치
        body = VGroup(a, b, c).arrange(DOWN, buff=0.4)
        fit_content(body)                       # ★ 이탈 예방: 내용 영역을 넘어서면 자동 축소
        self.play(Write(body))
        self.caption("설명 자막 문구")           # 자동 자막 구역 배치 및 레이아웃 상호 검사
        self.clear_screen()                     # ★ 컷 전환 전 클리어, 겹침 예방
```
규칙: **모든 콘텐츠는 우선 `VGroup().arrange()`로 그룹화 정렬한 뒤 `fit_content()`로 최종 피팅**합니다. 타이틀과 자막은 반드시 `title_bar()` 및 `caption()`을 사용합니다. 화면 전환 전에 `clear_screen()`을 수행하고, 아래첨자가 포함된 문자 기호는 `frow()`를 이용해 안전하게 조립합니다. `mathviz.py` 파일을 구현 씬 소스코드와 동일 폴더에 복사해 두십시오.

**② 자동 레이아웃 정적 분석 (렌더링 로그 분석):** `SafeScene`을 적용하면 매 `wait()` 시점마다 레이아웃 간섭을 진단하여 로그에 다음과 같이 기록합니다:
```
[layout][wait] ok                                  ← 이번 프레임은 정상 배치됨
[layout][wait] WARN 出界: Text('a²+b²') x[-6.0,16.0] … → fit_content()를 적용해 내용 영역 안으로 크기를 줄이십시오.
[layout][wait] WARN 文字重叠: Text('…') 与 Text('…') → 컷 전환 시점에 clear_screen()을 수행하지 않았습니다.
[layout] DONE 共发现 N 处布局问题
```
**비디오를 빌드한 후에는 렌더링 로그에서 `[layout]` 키워드를 찾아 반드시 `DONE 共发现 0 处(레이아웃 오류 0개 발견)` 상태인지를 확인하십시오.** 경고 메시지가 보이면 안내 좌표 정보에 맞춰 코드를 고친 뒤 다시 빌드하여 경고를 완전히 제거합니다.

**③ 폰트 미지원 문자 확인 (네모 □ 방지):** 코딩을 끝마치면 다른 분석 전에 먼저 다음 체크 스크립트를 돌려 글자 깨짐 유무를 체크하십시오 (PASS 시에만 다음 진행):
```bash
python3 .cursor/skills/math-explainer/scripts/check_text.py <주제>/scene.py
```
지정된 글꼴이 파일 내 모든 유니코드 문자를 온전히 지원하는지 확인하고 지원하지 않는 문자(예: `'ₙ'(U+2099)`)가 있다면 리포트해 줍니다.

> 시각 정보가 활성화된 CLI 쉘 환경에서는 정적 이미지를 뽑아 (`render.sh ... s`) PNG를 교차 점검할 수도 있지만, **시각적 채널이 닫혀 있더라도 위 3중 가드라인만 온전히 통과하면 고품질의 동영상을 오차 없이 딜리버리할 수 있습니다.**

---

## 3.6 생동감 넘치는 화면 연출 (색상 조합 + 모션 가이드라인)

어두운 기본 화면에 단순히 흰색 글씨만 한가득 띄우면 영상의 흐름이 단조로워집니다. 아래의 **디자인 원칙들을 정밀하게 준수**하십시오 (모두 `mathviz.py` 라이브러리로 제공됩니다):

**정돈된 색상 조합 (mathviz 색상 팔레트 사용):**
- 씬 시작 시 `self.add_backdrop()`을 호출하여 어두운 청색 그라데이션 및 주변부 소프트 라이팅 효과를 주어 깊이감을 더합니다.
- 제공 색상: `C_MAIN/C_SUB/C_OK/C_ACCENT/C_WARM/C_PURP`. **색상은 수학적 역할 구분을 위해서만 사용하십시오.** (예: 기준 축과 그리드는 어두운 회색, 기본 함수 곡선은 파란색, 강조 요소는 금색). 동종 원소는 동색을 유지하고 대조군에만 대조 색상을 사용합니다.
- **하나의 핵심 원소는 하나의 색상으로 고정**: 같은 대상(예: 주 곡선)은 영상의 시작부터 끝까지 같은 색을 유지해야 합니다. **매개변수 슬라이더가 바뀐다고 해서 곡선 자체의 색상을 무지개처럼 계속 바꾸는 행위는 금물입니다.** (주의가 분산되며 직관성을 흐립니다.) 값의 변화는 모양, 길이, 위치, 모션으로 표현하고 그래픽 객체에 무작위로 색을 입히지 마십시오.
- **나레이션이나 자막에서 그래픽의 '색상' 자체를 언급해 설명하지 마십시오.** (예: "노란색 선이 위로 가며..." 등). 색상은 단지 구분 장치일 뿐이며 해설은 오직 수학적 의미에 집중해야 합니다.
- 큰 메인 타이틀에는 듀얼 그라데이션(`.set_color_by_gradient(C_MAIN, C_SUB)`)을 가미해 세련되게 표현할 수 있습니다. 일반 도형을 그릴 때는 투명도가 들어간 안쪽 채우기를 동반하여 투명하고 가볍게 표현합니다: `.set_stroke(C_SUB, 4).set_fill(C_SUB, 0.12)`.

**동적 애니메이션 (정보가 전개되는 흐름 묘사):**
- 요소를 단순히 `FadeIn`이나 `Write`로만 나타나게 하지 마십시오. 기하 도형은 `GrowFromCenter`, `DrawBorderThenFill`, `SpiralIn` 등을 섞어 씁니다. 다수의 요소가 나타날 때는 `LaggedStart(*anims, lag_ratio=0.2)`를 써서 물 흐르듯 순차적으로 전개합니다.
- 상태 변화를 역동적으로 묘사하십시오: `.animate.shift/scale`, `Transform`, `ValueTracker`를 통한 실시간 수치 변동 대응, `MoveAlongPath` 등 활용.
- 핵심 유도 공식이 확정되는 순간 등에는 확실하게 강조 연출을 넣으십시오: `self.emphasize(m)` (부드러운 깜빡임 지시) 또는 `self.flash_on(m)` (외곽 바운딩 테두리 섬광 연출), 혹은 `Flash/Wiggle` 활용.
- 주요 곡선이나 최종 박스 공식에는 은은한柔光(Glow) 효과를 적용하십시오: `self.add(with_glow(graph, C_SUB))`.
- 살아있는 매개변수 점 표현: `always_redraw(lambda: Dot(axes.c2p(1, t.get_value()), color=C_ACCENT))`를 배치하고 주변에 투명도가 높은 더 큰 원을 중첩해 빛나는 포인트처럼 묘사합니다.

**정량적 품질 만족 기준 (체크리스트):**
- [ ] `add_backdrop()`이 추가되었으며, 3개 이상의 지정 테마 색상이 사용됨
- [ ] 매 컷마다 최소 1개 이상의 무브먼트/생성 애니메이션이 존재함 (순수 텍스트 서서히 나타나기 지양)
- [ ] 전체 영상에서 강조 애니메이션(emphasize/flash_on/Flash 등)이 3회 이상 가미됨
- [ ] 변화를 유도하는 부분에 실시간 그리기 updater 또는 ValueTracker가 최소 1곳 이상 사용됨
- [ ] 최종 유도된 수식에 `with_glow()` 또는 테두리 박스가 적용되고 화면이 2초 이상 홀드됨

**과유불급 방지**: 모든 특수 모션은 수학 원리 설명을 보조해야 합니다. 의미 없는 회전이나 무작위 입자 날림 등은 금지하며, **한 번에 화면상의 한 요소만 움직여서** 시선이 분산되는 것을 막습니다. 자막은 `caption()`을 사용해 정해진 자막바 위에 정돈되게 노출합니다.

**⚠️ "부속품 고립 유실" 현상 방지 (자주 하는 실수):** 빗금 채우기, 하이라이트 박스, 글로우 효과 등의 **데코용 객체**를 `self.add(...)`로 화면에 개별 배치한 후, 지울 때 메인 텍스트만 `FadeOut` 시키면 데코 객체들이 화면에 지저분하게 남게 됩니다. 이를 방지하는 두 가지 방법:
- **화면 전환 시 개별 제거 대신 `clear_screen()`을 일괄 수행**하여 비대상 요소를 한 번에 청소합니다.
- **주체와 데코 객체를 하나의 `VGroup`으로 묶어서** 제어합니다:
```python
box = SurroundingRectangle(ans, color=C_ACCENT)
glow = box.copy().set_stroke(C_ACCENT, 22, opacity=0.22).set_fill(opacity=0)
grp = VGroup(glow, box, ans)          # ★ 그룹화 수행
self.play(FadeIn(glow), Write(ans), Create(box))
# 이후 이동이나 FadeOut 시 grp를 대상으로 수행하면 글로우 효과와 테두리가 동반 움직여 찌꺼기가 남지 않습니다.
```

---

## 4. LaTeX 미설치 환경 대응 가이드 (수식 깨짐 구원법)

만약 진단 결과인 `check_env.py` 실행 보고에서 LaTeX가 설치되어 있지 않다고 뜨면, **절대로 `MathTex`나 `Tex` 클래스를 사용해서는 안 됩니다.** 빌드 시 `latex failed` 오류를 일으키고 중단됩니다. 대신 아래처럼 `Text`와 유니코드 특수문자 조합을 사용하십시오:

```python
# a² + b² = c² 수식을 작성하고자 할 때:
Text("a² + b² = c²", font="NanumGothic")
# 주로 사용하는 첨자 기호: ² ³  ; 아래첨자 숫자: ₁ ₂ ₅ ; 기호: × ÷ ≤ ≥ ≠ ≈ → ∞ √ ∫ Σ ∑ π θ Δ ° ± ⋅
Text("∫ f(x) dx", font="...")
Text("x₁ + x₂ = -b/a", font="...")
```
분수 형태나 큰 루트 등 구조적인 조합이 필요한 경우 `VGroup`으로 분자 텍스트, 분모 텍스트, 가로선(`Line`)을 수직 정렬해 수동 조립합니다. 구현이 너무 버거운 환경이라면 한 줄 선형 텍스트인 `(a+b)/c` 형태로 간소화해 표현하십시오.

> ⚠️ **한글 폰트에서 영문 아래첨자 알파벳은 사각형(■)으로 깨집니다!** 대표적인 시스템 한글 폰트들은 **아래첨자 숫자**(`₀-₉`)는 정상 포함하고 있어 `a₁` 이나 `x₂` 같은 표기는 잘 표현되지만, **아래첨자 알파벳** `ₙ`(U+2099), `ₖ`, `ᵢ` 등의 글꼴 데이터는 누락되어 있습니다. 따라서 `aₙ`, `Sₙ`을 `Text`로 직접 출력하면 `a■`, `S■`처럼 깨져 보입니다. 위첨자 알파벳도 마찬가지입니다. 세 가지 해결책이 있습니다:
> 1. 수식 표현 및 자막 자막에서 **문구를 변형해 첨자 사용을 최소화**합니다: 예컨대 `a₁+aₙ` 대신 "첫째항과 마지막 항의 합", `Sₙ` 대신 "첫 n항까지의 합", `aₙ` 대신 "n번째 항"으로 텍스트를 풀어 작성합니다.
> 2. `aₙ` 이나 `Sₙ` 과 같은 첨자 기호를 화면에 꼭 표시해야 하는 상황이라면, **VGroup을 이용해 일반 알파벳 2개를 크기와 오프셋을 조절해 첨자처럼 강제 배치**합니다:
> ```python
> def frow(spec, scale=0.8, color=WHITE):
>     parts = []
>     for it in spec:                      # 단일 문자열 = 일반 텍스트, 튜플("a", "n") = 변수 a 옆에 아래첨자 n 합성
>         if isinstance(it, tuple):
>             b = Text(it[0], font=ZH).scale(scale)
>             s = Text(it[1], font=ZH).scale(scale*0.6)
>             s.next_to(b, RIGHT, buff=0.03).align_to(b, DOWN).shift(DOWN*scale*0.12)
>             parts.append(VGroup(b, s))
>         else:
>             parts.append(Text(it, font=ZH).scale(scale))
>     return VGroup(*parts).arrange(RIGHT, buff=0.12).set_color(color)
> # 호출 예시: frow([("S","n"), " = n * (", ("a","1"), " + ", ("a","n"), ") / 2"], scale=0.9)
> ```
> 3. 시스템에 LaTeX 환경을 완벽하게 세팅하고 `MathTex(r"S_n = \frac{n(a_1+a_n)}{2}")`와 같이 원본 LaTeX 문법을 활용합니다.
> **참고: 웹 페이지 HTML 수식에서는 이 제약을 받지 않습니다.** 브라우저상의 KaTeX는 가상 웹 폰트를 통해 아래첨자 알파벳 `S_n`, `a_n`을 아무 문제 없이 유려하게 처리하므로 안심하고 `$S_n$` 표현식을 그대로 사용하면 됩니다.

> ⚠️ **MathTex 클래스 이외의 컴포넌트도 LaTeX를 백그라운드에서 호출합니다!** 아래의 API들은 내부 수식 묘사를 위해 LaTeX를 은밀히 실행하므로 LaTeX 미설치 환경에서 작동 시 `FileNotFoundError: latex`를 유발합니다:
> - `Axes(..., axis_config={"include_numbers": True})` — 좌표축 숫자를 생성할 때 호출됨
> - `axes.get_axis_labels(...)` — 기본 축 라벨링이 MathTex로 구현됨
> - `DecimalNumber(...)` / `Integer(...)` / `Variable(...)` — 수치 변경 묘사 시 호출됨
> - `BarChart`, `NumberLine(include_numbers=True)`, `add_coordinates()` 등 숫자가 적히는 모든 내장 클래스
>
> **LaTeX가 없는 시스템 환경에서의 좌표계 작성 기법** (Text로 수치와 라벨을 직접 배치):
> ```python
> axes = Axes(x_range=[-3,3,1], y_range=[-6,8,2], x_length=7, y_length=5.4, tips=False)  # include_numbers 옵션 제외
> xlab = Text("x", font=ZH).scale(0.5).next_to(axes.x_axis.get_end(), DR, buff=0.12)
> ylab = Text("y", font=ZH).scale(0.5).next_to(axes.y_axis.get_end(), UL, buff=0.12)
> ticks = VGroup(*[Text(str(v), font=ZH).scale(0.35).next_to(axes.c2p(v,0), DOWN, buff=0.12)
>                  for v in [-2,-1,1,2]])
> # 수치 변동도 DecimalNumber 대신 일반 Text 객체를 만들고 값 갱신 시점마다 Text를 다시 그려 updater로 추종합니다:
> readout = always_redraw(lambda: Text(f"n = {t.get_value():+.1f}", font=ZH).scale(0.6).to_corner(UR))
> ```
> 이에 대한 실제 작동 코드는 `cookbook` 내의 「无 LaTeX 坐标系 + 动态曲线」 레시피를 참고해 그대로 사용하십시오.

> 미려한 수식 표현이 반드시 필수적인 주제라면 setup 스크립트 안내에 따라 호스트 환경에 LaTeX 환경을 완전히 빌드한 뒤 `MathTex`를 사용하는 방안을 권장합니다. 환경 구성을 최소화하고자 한다면 `Text` 유니코드 대안 방식을 완벽하게 마스터하십시오. 두 접근 방식을 혼용해서 사용하지 마십시오.

**한글 텍스트 출력 주의**: `Text` 선언 시 폰트를 강제하지 않으면 환경에 따라 시스템 기본 영문 폰트가 잡혀 한글이 모조리 사각형 박스로 깨질 수 있습니다. 반드시 아래처럼 한글 폰트를 매번 선언하십시오:
```python
Text("한글 문장입니다.", font="NanumGothic")  # Windows/Linux용 예시, macOS는 "PingFang SC" 등
```
`MathTex` 문자열 내부에서 한글을 쓰려면 `\text{한글}` 형식을 취하고 한글을 지원하는 TeX 컴파일 컴포넌트가 세팅되어야 하므로 구현 난이도가 높습니다. 되도록 한글 텍스트는 순수 `Text` 클래스로 따로 분리해서 표현하십시오.

---

## 5. Manim 신규-구식 API 비교 참조표 (오류 및 경고 해결)

| 구버전 (사용 금지) | 신버전 (이 규격을 사용할 것) |
|------------|--------------|
| `ShowCreation` | `Create` |
| `TextMobject("..")` | `Text("..")` 또는 `Tex("..")` |
| `TexMobject("..")` | `MathTex("..")` |
| `axes.get_graph(f)` | `axes.plot(f)` |
| `axes.get_graph_label` | `axes.get_graph_label` (작동은 하나, 보통 `axes.plot` 후 `MathTex` 또는 `Text`를 수동 배치해 겹침 회피) |
| 수동 틱 기호(V표시) 직접 드로잉 | `Text("✓")` 또는 내장 `Checkmark` 컴포넌트 사용 |
| `get_axis_labels()` 옛 파라미터 구조 | `axes.get_axis_labels(x_label="x", y_label="y")` |
| `self.play(ApplyMethod(m.shift, UP))` | `self.play(m.animate.shift(UP))` |
| 클래스 내부 정적 변수 `CONFIG = {...}` | `__init__` 초기화 생성자 파라미터 또는 인스턴스 멤버 변수 직접 할당 |
| `VMobject.set_color_by_gradient` | 여전히 지원되나, 단일 제어 시 `set_color(color)` / `set_fill` 등으로 나누어 사용 권장 |

특정 API나 파라미터의 존재 여부가 의심스러울 때는 환경 내 CLI 쉘에서 `python -c "from manim import X"`를 실행해 예외가 안 뜨는지 테스트해 보거나 Manim 커뮤니티 개발 가이드(https://docs.manim.community )를 탐색하십시오.

---

## 6. 변수 연동 애니메이션: ValueTracker + always_redraw

매개변수의 변동에 연동되어 좌표상의 점, 그래프 곡선, 영역 표시가 동적으로 부드럽게 재드로잉되는 애니메이션 구현 방식입니다:
```python
t = ValueTracker(0)
dot = always_redraw(lambda: Dot(axes.c2p(t.get_value(), func(t.get_value())), color=YELLOW))
self.add(dot)
self.play(t.animate.set_value(5), run_time=3, rate_func=linear)
```
- `always_redraw(fn)`: 매 프레임 재생 시점마다 `fn()` 콜백을 호출해 화면의 드로잉 객체를 실시간 갱신합니다. 특정 매개변수에 종속되어 움직이는 포인트나 라벨을 구현하는 데 최적화되어 있습니다.
- 객체 자체에 updater 리스너를 결합할 수도 있습니다: `mobj.add_updater(lambda m: m.next_to(dot, UP))`. 연출 완료 후에는 누수를 막기 위해 `mobj.clear_updaters()`를 수행하십시오.
- `axes.c2p(x, y)` (coordinates to point) 메서드는 사용자가 구성한 가상의 수학적 좌표값 (x, y)를 화면 디바이스 상의 3차원 화면 좌표 포인트로 매핑 변환합니다. 역변환은 `p2c`입니다.

---

## 7. 좌표계 생성 및 함수 그리기

```python
axes = Axes(
    x_range=[-3, 3, 1], y_range=[-1, 9, 2],
    x_length=8, y_length=5,
    axis_config={"include_numbers": True},
).to_edge(DOWN)
labels = axes.get_axis_labels(x_label="x", y_label="y")
graph = axes.plot(lambda x: x**2, color=BLUE)
self.play(Create(axes), Write(labels))
self.play(Create(graph))
# 접선/적분 구간 면적/수직 가이드선 묘사:
area = axes.get_area(graph, x_range=[0, 2], color=GREEN, opacity=0.4)
v_line = axes.get_vertical_line(axes.c2p(2, 4))
```
- 함수를 정의할 때 값이 비약적으로 발산하여 화면 전체를 덮거나 렌더 에러가 뜨는 것을 방지하기 위해 함수 정의 역 범위를 제한하십시오: `axes.plot(f, x_range=[0.1, 3])`.
- 이산 데이터(Discrete Data)의 경우: `axes.plot_line_graph(x_values=[...], y_values=[...])` 등을 이용하십시오.

---

## 8. 카메라 무브먼트 (선택 연출)

카메라 무빙(줌인, 줌아웃, 카메라 시선 평행이동)을 동반하고 싶을 때는 `MovingCameraScene`을 활용합니다:
```python
class Demo(MovingCameraScene):
    def construct(self):
        ...
        self.play(self.camera.frame.animate.scale(0.5).move_to(dot))
```
3D 렌더링 시에는 `ThreeDScene` 상속 및 `self.set_camera_orientation(phi=70*DEGREES, theta=45*DEGREES)`을 명시합니다. 3D 씬은 좌표 및 회전축 제어가 매우 복잡하고 시각 점검 비용이 극도로 크므로, 꼭 필요한 정리가 아닌 경우 가급적 평면 2D 씬으로 구상하십시오.

---

## 9. 자주 발생하는 에러 상황 대응 종합 사전 (Troubleshooting)

| 에러 문구 / 현상 | 원인 파악 | 조치 사항 |
|-----------|------|------|
| pycairo 빌드 실패 / `Dependency lookup for cairo failed` / `pkg-config ... not found` | 시스템 OS 수준의 그래픽 렌더링 기초 바이너리 패키지가 누락됨 | macOS: `brew install cairo pango pkg-config` 실행 / Linux: `apt-get install libcairo2-dev libpango1.0-dev pkg-config` 실행 (설치 쉘 스크립트에 기본 내장되어 있으나, 권한 에러 등으로 미설치된 경우 수동 패키지 매니저로 구성 후 재빌드) |
| `manim` 명령 실행 불가 / `No module named manim` | 마님 가상환경(venv)이 활성화되어 있지 않음 (가상환경 기본 설치 경로 `~/.cache/manim-explainer-venv`) | 제공된 `render.sh` 혹은 `check_env.py` 실행 시 내부에서 해당 venv를 강제 감지하여 켜주므로 헬퍼 쉘을 적극 활용하십시오. 직접 실행하려면 `source ~/.cache/manim-explainer-venv/bin/activate` 수행 |
| `LaTeX compilation error` / `latex failed` | LaTeX 컴파일 환경이 없는 상태에서 `MathTex`/`Tex` 사용 시도 | OS에 LaTeX 환경을 빌드하거나, 모든 수식 묘사를 §4 가이드라인을 참고해 `Text` 유니코드 대안 기호 방식으로 변환하십시오. |
| `FileNotFoundError: 'latex'` 예외 발생 (코드상 MathTex를 쓰지 않았는데도 발생) | `include_numbers=True`, `get_axis_labels`, `DecimalNumber`, `Integer` 등의 내장 메서드가 수식 번역을 위해 내부적으로 LaTeX를 자동 호출함 | 좌표계 묘사 시 해당 옵션을 끄고, 숫자는 Text를 사용해 직접 루프로 순회하여 그려 배치하십시오 (§4 무 LaTeX 좌표계 구현법 참고) |
| 함수 그래프 아래쪽 영역에 뜬금없이 거대하고 반투명한 색상 박스가 화면을 덮음 | `axes.plot(...)` 반환 곡선 객체 자체에 직접 `set_opacity()`를 적용해 버리면 내부 선 채우기 정보까지 강제 활성화되어 면적이 칠해집니다. | 곡선은 테두리(stroke)선 두께와 투명도만 개별 할당하십시오: `.set_stroke(GREY, width=2.5, opacity=0.6)`. 만약을 대비해 `.set_fill(opacity=0)`도 병행 선언하면 좋습니다. |
| 컷 전환 후 다음 씬으로 넘어갔는데 하이라이트 박스나 글로우 데코 잔상이 남아있음 | 데코 객체를 단독으로 add한 후, 제거 시점에는 메인 글자만 FadeOut 처리하여 데코용 객체 복제본이 고립 유실됨 | 화면 전환 시 `clear_screen()` 메서드를 수행해 잔존하는 원치 않는 비대상 객체를 전체 폐기하거나, 글자와 데코 박스를 하나의 `VGroup`으로 묶어 함께 생명주기를 다루십시오 (§3.6 참고) |
| 공식 내부의 특정 수식 마크다운 문자에서 컴파일 에러 발생 | TeX 파서 문법 오류 또는 백슬래시 탈출문자 변형 | 수식 표현 문자열 작성 시 맨 앞에 raw 문자열 지시자인 `r`을 반드시 붙이고 (`r"..."`), 백슬래시 구문이 망가지지 않았는지 대조하십시오. |
| `NameError: name 'ShowCreation'` | 구식 버전 API의 부적절한 호출 | §5의 신구 API 대조표를 확인하고 최신 API 명명법(`Create`)으로 치환하십시오. |
| `AttributeError: 'Axes' object has no attribute 'get_graph'` | 구식 API 사용 | `axes.plot`으로 교체하십시오. |
| 렌더 빌드는 끝나는데 mp4 결과 파일이 저장되지 않음 | `-s` 플래그 인가로 정적 스틸 이미지만 뽑았거나, Scene 클래스 명과 인자 매핑을 오타 낸 경우 | `render.sh` 인수 끝에 `m`을 주어 렌더하고, 호출 쉘에 기재한 Scene 이름과 파이썬 파일 내 클래스명의 대소문자가 정확히 일치하는지 비교하십시오. |
| 한국어 글자가 모조리 사각형 박스(□)로 깨져서 출력됨 | 선택한 폰트가 한글 유니코드 글꼴을 가지지 않음 | `font="NanumGothic"`과 같이 한글 전용 시스템 폰트 패밀리 명을 텍스트 인자로 명시해 지정하십시오. |
| `aₙ` 이나 `Sₙ` 과 같은 변수에서 첨자 알파벳이 사각형(■)으로 출력됨 | 한글 시스템 폰트 세트 내에 첨자용 소문자 알파벳 유니코드 자형이 포함되지 않음 | 단어 어휘 자체를 서술형으로 풀거나, `frow` 결합 모듈을 활용해 아래첨자 형태로 글자 크기/y좌표를 튜닝 조립하거나, LaTeX를 구동하십시오 (§4 참고). |
| 화면 요소들이 제멋대로 엉켜서 렌더링되거나 경계선을 벗어남 | 이전 화면 리셋 누락 / 정렬 뼈대 미사용 / 스케일 조정 실패 | §3의 정렬 철칙 리스트를 보고 `FadeOut` 및 `VGroup.arrange()`, `fit_content()` 방식을 충실하게 재배열하십시오. |
| `.animate` 구문을 태우고 180도 회전을 주었으나 아무 연출이 실행되지 않음 | 시작 상태와 끝 상태가 점 대칭으로 일치해 마님이 회전 프레임 보간을 계산하지 못함 | `Rotate(mobj, PI)` 와 같은 회전 전용 액션을 호출하십시오. |
| 렌더링 빌드가 끝나지 않고 컴퓨터가 멈추거나 오랜 시간 대기함 | 고화질 옵션을 주었거나, 매 프레임 과도한 redrawing 연산이 루프를 타고 부하를 일으킴 | 개발 중 확인 작업 시에는 `s`(정적 이미지) 또는 `l`(저화질)을 줘서 빠르게 확인하고, `always_redraw` 안에 복잡한 레이아웃 자동 루프를 연동하지 마십시오. |
| `c2p` 변환 좌표 계산값이 이상하게 오프셋을 이탈함 | 좌표계 axes가 화면에 배치(add/play)되기도 전에 좌표 계산 변환을 수행함 | 좌표계 인스턴스를 먼저 선언 및 배치한 이후, 또는 axes 내부 스케일링 세팅 처리가 마무리된 뒤에 `c2p` 변환을 호출하십시오. |
| set_color 등으로 채색을 명시했으나 화면의 객체가 여전히 어두운 검정색/흰색임 | stroke(테두리) 속성만 색을 입히고 fill(채우기) 투명도가 0으로 투명하게 세팅되어 속이 빈 경우 | `set_fill(color, opacity=0.8)`과 같이 채우기 속성 값을 양수로 할당하십시오. |

이외의 기타 모르는 예외는 traceback 하단부 에러 라인을 읽고 cookbook을 비교하거나 뼈대 코드를 점검하십시오.

---

## 10. 프로덕션 마이그레이션 및 꿀팁 (선택 사항)

**여러 컷 병합**: 개별 Scene으로 만들어진 다수의 mp4 결과 파일들을 ffmpeg 도구를 활용해 무손실 병합하는 쉘 명령어입니다:
```bash
printf "file '%s'\n" media/videos/scene/720p30/*.mp4 > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy final.mp4
```
(다만, 자막과의 동기화 및 부드러운 오디오 처리를 위해서는 모든 연출 흐름을 단일 Scene 내에 나열해 `clear_screen`으로 씬 전환을 묘사하는 방식이 가장 견고하고 추천됩니다.)

**자동 나레이션 오디오 연계**: `manim-voiceover` 플러그인을 환경에 결합하여 `with self.voiceover(text="...") as tracker:` 구문을 사용하면 나레이션 음성 파일 길이와 오디오 싱크에 맞춰 비디오 프레임 시간을 마님이 알아서 맞춰 렌더링해 줍니다. 오프라인 음성 엔진(gTTS, pyttsx3 등) 또는 클라우드 TTS가 활성화된 시스템 환경에서 추가 탑재하여 사용할 수 있습니다.

**GIF 움짤 생성**: 빌드 스크립트 실행 인자 끝에 `--format gif` 옵션을 결합하거나, 완성된 mp4 비디오를 대상으로 ffmpeg를 돌려 변환합니다.

**특정 프레임만 스크린샷 획득**: `-s` 플래그를 넘겨 실행하면 빌드 마지막 프레임을 이미지로 캡처해 줍니다. 중간 시점의 프레임 이미지가 필요하다면 해당 시점 이후의 코드를 잠시 주석 처리하고 `-s` 렌더를 태우면 손쉽게 결과물을 얻을 수 있습니다.

---

*참고 자료: Manim 공식 가이드 도메인 https://docs.manim.community / 공식 예제 보관소 https://docs.manim.community/en/stable/examples.html / 소스코드 저장소 https://github.com/ManimCommunity/manim .*
