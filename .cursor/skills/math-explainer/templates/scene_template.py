"""수학 설명 비디오 뼈대 (「유도/증명」을 핵심으로 두며, 비시각적 모델을 위한 가드레일 포함).

⚠️ 실행 모델(주로 화면을 직접 보지 못하는 경우)용 가이드라인: 본 템플릿은 mathviz.SafeScene을 기반으로 작동합니다:
   - self.caption() 또는 self.wait()가 호출될 때마다 화면 이탈/중첩 유효성 검사가 자동 동작하여, 경고가 발생할 시
       [layout][...] WARN 화면이탈/텍스트중첩 ...
     로그를 터미널에 출력합니다. 빌드 완료 후 로그 파일에서 `[layout]`을 검색하여 WARN이 없는 것을 확인하십시오.
   - 아래의 3가지 핵심 규칙만 준수하면 고품질의 레이아웃을 완성할 수 있습니다:
       1) 각 장면의 콘텐츠는 먼저 VGroup으로 묶어 .arrange()로 정렬한 뒤, fit_content()로 스케일 피팅하여 이탈을 방지합니다.
       2) 타이틀은 title_bar(), 자막은 caption() 메서드를 활용하십시오. 정해진 안전 구역에 자동 배치됩니다.
       3) 다음 지식 포인트로 넘어가기 전에 반드시 clear_screen()을 수행해 이전 잔존 오브젝트와 겹치는 것을 방지합니다.

⚠️ 금기 사항: 반드시 시청자가 「결론이 도출되는 과정」을 눈으로 보게 하십시오. 증명 형태의 영상은 먼저 example_pythagoras_proof.py를 읽어 보십시오.

사용법: 이 파일과 [mathviz.py]를 함께 주제 폴더인 <주제>/ 경로에 복사한 후, TITLE을 변경하고 스토리보드에 맞춰 derive_step을 구현합니다.
렌더링 명령:
  bash .cursor/skills/math-explainer/scripts/check_text.py <주제>/scene.py     # 폰트 깨짐 정적 검사
  bash .cursor/skills/math-explainer/scripts/render.sh   <주제>/scene.py MathExplainer s   # 정적 이미지 빌드
  bash .cursor/skills/math-explainer/scripts/render.sh   <주제>/scene.py MathExplainer m   # 드래프트 비디오 빌드
"""
from manim import *
from mathviz import (SafeScene, fit_content, frow, with_glow,
                     ZH, C_MAIN, C_ACCENT, C_OK, C_SUB, C_WARM)

TITLE = "예시: <주제명>"


class MathExplainer(SafeScene):
    def construct(self):
        self.add_backdrop()          # 어두운 청색 배경 + 코너 소프트 라이트 효과 (분위기)
        self.title_bar(TITLE)        # 그라데이션 타이틀 + 강조 하단 언더라인
        self.intro_question()
        # —— 유도/증명 주선율 (비디오 핵심, 전체 분량의 50% 이상 차지 필요) ——
        self.derive_step_1()
        self.derive_step_2()
        self.derive_step_3()
        self.conclude()

    # 문제 제기
    def intro_question(self):
        q = Text("알아보고자 하는 문제: <여기에 유도할 문제를 기재하십시오>", font=ZH).scale(0.7)
        q.set_color_by_gradient(C_MAIN, C_SUB)        # 시각 효과: 그라데이션 텍스트
        fit_content(q)
        self.play(FadeIn(q, shift=UP * 0.4, scale=1.05))
        self.emphasize(q)                              # 중요 지점 강조
        self.caption("먼저 문제를 제시하여, 결론에 대해 궁금증을 자아내는 흐름을 유도합니다.", wait=1.8)
        self.clear_screen()

    # 유도 1단계 (구체적인 기하/도형을 만들어 나가며, 명확한 배색 적용)
    def derive_step_1(self):
        # TODO: 스토리보드의 그래픽으로 변경하십시오. 아래는 글로우 효과를 입힌 예시 도형입니다.
        shape = Circle(radius=1.3).set_stroke(C_SUB, 4).set_fill(C_SUB, 0.12)
        label = Text("유도 1단계: <현재 화면에서 진행되는 동작 설명>", font=ZH).scale(0.55).set_color(C_OK)
        body = VGroup(shape, label).arrange(DOWN, buff=0.5)
        fit_content(body)
        self.play(GrowFromCenter(shape, rate_func=smooth), run_time=1.0)   # 생동감 넘치는 등장 연출
        self.add(with_glow(shape, C_SUB))                                  # 글로우 라이트 적용
        self.play(Write(label))
        self.caption("나레이션: 왜 이렇게 조작할 수 있는지, 또는 이 단계를 통해 얻은 효과가 무엇인지 설명합니다.")
        self.clear_screen()

    # - 유도 2단계 (앞선 단계를 바탕으로 논리를 진전시키며, 변화 과정을 애니메이션화)
    def derive_step_2(self):
        sq = Square(side_length=2.2).set_stroke(C_MAIN, 4).set_fill(C_MAIN, 0.12)
        body = VGroup(sq, Text("유도 2단계: <논리적 흐름 진전>", font=ZH).scale(0.55).set_color(C_MAIN)).arrange(DOWN, buff=0.5)
        fit_content(body)
        self.play(DrawBorderThenFill(sq))
        self.play(sq.animate.set_fill(C_WARM, 0.18).set_stroke(C_WARM, 4),
                  rate_func=there_and_back, run_time=1.2)                   # 애니메이션 모션으로 변화 묘사
        self.play(Write(body[1]))
        self.caption("나레이션: 이 단계가 성립하는 근거 및 인과 관계를 설명합니다.")
        self.clear_screen()

    # 유도 3단계 (결론 도출)
    def derive_step_3(self):
        body = Text("유도 3단계: 앞선 두 단계를 바탕으로 결론을 도출합니다", font=ZH).scale(0.62).set_color(C_ACCENT)
        fit_content(body)
        self.play(Write(body))
        self.flash_on(body)                                                # 강조
        self.caption("나레이션: 드디어 최종 결론에 도달하였습니다.", wait=2.2)
        self.clear_screen()

    # 마무리 (결론 강조 테두리 박스 + 글로우 효과 적용 후 정지 화면)
    def conclude(self):
        result = frow([("S", "n"), " = <결론 공식 수식>"], scale=1.1, color=C_ACCENT)
        box = SurroundingRectangle(result, color=C_ACCENT, buff=0.3, corner_radius=0.12)
        glow = box.copy().set_stroke(C_ACCENT, 22, opacity=0.22).set_fill(opacity=0)
        grp = VGroup(glow, box, result)   # ★ 테두리 박스와 글로우 데코 객체는 메인 수식과 하나의 VGroup으로 함께 묶어야 컷 전환 시 찌꺼기 잔상이 남지 않습니다.
        fit_content(grp)
        self.play(FadeIn(glow), Write(result), Create(box))
        self.emphasize(result)
        self.caption("한 줄 요약으로 논리 흐름을 갈무리합니다.", wait=2.0)
