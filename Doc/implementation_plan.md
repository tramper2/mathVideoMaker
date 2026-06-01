# mathVideoMaker 한국어 마이그레이션 계획서

중국어로 작성된 `mathVideoMaker` 프로젝트(Cursor Agent Skill, 관련 가이드, 템플릿, 스크립트 포함)를 한국어 버전으로 마이그레이션합니다.

## 변경 제안 내용

코드의 작동 논리, 경로, 설정 및 코드 구문은 변경하지 않고 유지하면서, 사용자에게 노출되는 텍스트, 코드 주석, docstring, 터미널 출력 메시지, 가이드 문서를 중국어에서 한국어로 번역합니다.

### 프로젝트 루트 (Project Root)

#### [MODIFY] [README.md](file:///D:/Study/GitProject/mathVideoMaker/README.md)
- 저장소 설명, 기능 안내, 설치 단계, 사용 방법, 디렉터리 구조 설명을 한국어로 번역합니다.

---

### Cursor Skill 정의

#### [MODIFY] [SKILL.md](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/SKILL.md)
- Skill 정의부의 description, 핵심 원칙, 단계별 실행 지침(A~E 단계), 품질 기준 체크리스트, 자주 발생하는 오류 문제 해결 표를 한국어로 번역합니다.

---

### 참고 자료 (References)

#### [MODIFY] [interactive-web-guide.md](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/references/interactive-web-guide.md)
- 대화형 웹 애플리케이션(HTML) 설계 및 개발 가이드를 한국어로 번역합니다.

#### [MODIFY] [manim-cookbook.md](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/references/manim-cookbook.md)
- 시각적 코드 구현 패턴을 담고 있는 Manim 쿡북 가이드를 한국어로 번역합니다.

#### [MODIFY] [manim-guide.md](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/references/manim-guide.md)
- Manim 개발 규범, 레이아웃 규칙, 텍스트 중첩 방지 기법, 자주 발생하는 실수 정리 문서를 한국어로 번역합니다.

#### [MODIFY] [pedagogy-and-storyboard.md](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/references/pedagogy-and-storyboard.md)
- 교육적 접근법(교수법) 및 스토리보드 작성 가이드를 한국어로 번역합니다.

---

### 스크립트 (Scripts)

#### [MODIFY] [check_env.py](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/scripts/check_env.py)
- 환경 검사 스크립트 내 터미널 출력 로그, 예외 메시지, macOS/Linux 용 환경 설정 안내 메시지를 한국어로 번역합니다.

#### [MODIFY] [check_text.py](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/scripts/check_text.py)
- 폰트/글자 확인 스크립트의 로그 출력, 경고 문구 및 한글 폰트 관련 안내를 한국어로 번역합니다.

#### [MODIFY] [check_web.py](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/scripts/check_web.py)
- 웹 에셋 검증 스크립트의 유효성 검사 출력 결과, 체크리스트 설명, 에러 로그를 한국어로 번역합니다.

#### [MODIFY] [render.sh](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/scripts/render.sh)
- 쉘 스크립트 주석, 사용법 설명 및 echo 출력 문구를 한국어로 번역합니다.

#### [MODIFY] [setup_manim.sh](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/scripts/setup_manim.sh)
- 쉘 스크립特 주석, 실행 단계 설명, 경고 문구 및 echo 출력 문구를 한국어로 번역합니다.

---

### 템플릿 (Templates)

#### [MODIFY] [example_pythagoras_proof.py](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/templates/example_pythagoras_proof.py)
- 피타고라스 정리 증명 예제 내의 파이썬 주석, 시각화 텍스트 레이블, 나레이션 캡션을 한국어로 번역합니다.

#### [MODIFY] [interactive_template.html](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/templates/interactive_template.html)
- HTML 내의 텍스트 설명, 레이블명, 페이지 제목, 자바스크립트 주석을 한국어로 번역합니다.

#### [MODIFY] [mathviz.py](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/templates/mathviz.py)
- 안전 영역 레이아웃 유효성 검사 경고 텍스트, 폰트 에러 경고 및 주석을 한국어로 번역합니다.

#### [MODIFY] [scene_template.py](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/templates/scene_template.py)
- 장면 템플릿 내의 docstring, 변수 주석, 플레이스홀더 텍스트, 자막 캡션을 한국어로 번역합니다.

#### [MODIFY] [storyboard.md](file:///D:/Study/GitProject/mathVideoMaker/.cursor/skills/math-explainer/templates/storyboard.md)
- 스토리보드 마크다운 템플릿 구조, 표(table) 열 헤더, 가이드 문구를 한국어로 번역합니다.

---

## 검증 계획

### 자동 테스트
- 파이썬 환경 검사 및 유효성 검증 스크립트 실행:
  - `python3 .cursor/skills/math-explainer/scripts/check_env.py`
  - `python3 .cursor/skills/math-explainer/scripts/check_text.py`
  - `python3 .cursor/skills/math-explainer/scripts/check_web.py`
- 번역된 터미널 로그 출력이 올바르고 문법 에러가 없는지 확인합니다.

### 수동 검증
- 수정된 각 파일의 변경 사항(diff)을 비교하여 모든 중국어 텍스트가 자연스러운 한국어로 명확히 번역되었는지 확인합니다.
