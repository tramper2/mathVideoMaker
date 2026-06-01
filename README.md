# mathVideoMaker

요구사항에 따라 **「수학 설명 동영상」(Manim으로 MP4 렌더링)과 「대화형 웹 페이지」(자체 포함 HTML)를 동시에 생성**하고 구현 디테일을 완성도 있게 다듬어주는 Cursor Agent Skill입니다. 성능이 비교적 낮거나 시각 능력이 없는 모델이라도 안정적으로 정확하고 생동감 넘치는 콘텐츠를 제작할 수 있도록 돕습니다.

참고 구현: [ManimCommunity/manim](https://github.com/ManimCommunity/manim) (Manim Community v0.20+ 기반).

## 주요 기능
- **설명 동영상**: Manim을 사용하여 수학/물리 개념의 **유도 과정**을 애니메이션화하고 MP4로 렌더링합니다.
- **대화형 웹 페이지**: KaTeX 공식과 canvas 상호작용이 포함된 단일 파일 HTML을 생성하여, 시청자가 매개변수를 직접 조절하며 실시간 변화를 확인할 수 있도록 합니다.
- **디자인 공유**: 동영상과 웹 페이지가 **동일한 디자인**(개념, 표기법, 매개변수, 색상표)을 공유하고 서로 보완합니다. 동영상은 원리를 설명하고, 웹 페이지는 직접 조작하며 이해하도록 돕습니다.

## 디자인 핵심 요약 (이 Skill이 특별한 이유)
- **「이유」 설명**: 단순히 결론만 보여주는 것이 아니라, 유도 및 증명 과정을 강제로 보여주도록 합니다. (나레이션 없이 화면만 봐도 이해할 수 있는지 강제 자가 진단 포함)
- **비시각적 모델의 품질 보장**: "눈으로 보고 수정하는 것" 대신 텍스트 기반 검사 도구를 사용합니다.
  - `SafeScene` 렌더링 시 레이아웃 경고(화면 벗어남/겹침)를 `[layout]` 로그로 자동 출력
  - `check_text.py`를 통해 사용 중인 폰트에 없는 글자가 있는지 정적 검사 (글자가 네모(□)로 깨지는 현상 방지)
  - `check_web.py`를 통해 웹 페이지 정적 검사 (공식/ID/슬라이더/canvas/레이아웃/JS 문법 검사)
- **기계적 레이아웃 + 생동감**: 안전 영역 + `fit_content`를 활용한 화면 벗어남 방지, 어두운 테마 + 글로우(glow) 효과 + 강조 애니메이션, 배경 패딩이 적용된 자막.

## 설치 방법
이 저장소의 `.cursor/skills/math-explainer/` 폴더를 프로젝트(또는 개인 환경) 아래로 복사합니다.

```bash
# 방법 1: 프로젝트 루트에 복제 (프로젝트 내에서만 스킬 활성화)
git clone https://github.com/GordenSun/mathVideoMaker.git
cp -R mathVideoMaker/.cursor/skills/math-explainer  내_프로젝트/.cursor/skills/

# 방법 2: 개인 전역 스킬로 설정 (모든 프로젝트에서 사용 가능)
cp -R mathVideoMaker/.cursor/skills/math-explainer  ~/.cursor/skills/
```

## 환경 설정 (동영상 생성에만 필요, 웹 페이지 단독 생성 시 건너뛰기 가능)
macOS / Linux:
```bash
bash .cursor/skills/math-explainer/scripts/setup_manim.sh   # manim + ffmpeg + 시스템 라이브러리 + fonttools 설치
python3 .cursor/skills/math-explainer/scripts/check_env.py  # 환경 진단
```
> macOS 주요 의존성: `cairo`, `pango`, `pkg-config` (pycairo 빌드에 필수적이며 스크립트에 포함됨). 수식의 경우 LaTeX 설치를 권장하나, 없을 경우 `Text`/`frow`를 사용해 작성할 수 있습니다.

## 사용 방법
Cursor 에이전트에게 채팅창을 통해 자연스럽게 요청하세요. 예:
- "피타고라스 정리의 증명 동영상을 만들어줘"
- "초등학생 수준으로 5×□ = 4×□ + 7을 설명해줘"
- "n의 변화에 따른 y=n·x² 그래프를 설명해줘"

에이전트는 `SKILL.md`를 읽고 단계별 절차에 따라 **동영상 + 대화형 웹 페이지**를 동시에 제작합니다. 제작 완료된 결과물은 주제별 폴더의 루트(`<주제>/<장면이름>.mp4` 및 `<주제>/index.html`)에 저장됩니다.

## 디렉터리 구조
```
.cursor/skills/math-explainer/
├── SKILL.md                       # 메인 워크플로우: 단계별 프로세스 + 검증 관문
├── references/                    # 교수법/스토리보드, Manim 안내서, 레시피, 웹 개발 가이드
├── scripts/                       # setup / check_env / check_text / check_web / render
└── templates/                     # 장면 골격, mathviz 가드레일, 골든 예제, 웹 및 스토리보드 템플릿
```
