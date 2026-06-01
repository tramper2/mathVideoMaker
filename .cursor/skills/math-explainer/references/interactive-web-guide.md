# 대화형 수학 웹 페이지 가이드

목표: 브라우저에서 더블 클릭만으로 바로 열리는 **단일 자체 포함(self-contained) HTML 파일**을 제작하는 것입니다. 설명 문구, 올바르게 렌더링된 수식, 그리고 **실제 그래픽 변화를 일으키는 최소 한 개 이상의 상호작용 조작기(슬라이더 등)**가 포함되어야 합니다.

> **웹 페이지는 동영상의 '직접 조작해 볼 수 있는 버전'으로, 동영상과 세트로 묶여 인도됩니다.** 스토리보드 단계에서 정한 「공유 디자인 규격」을 그대로 적용해야 합니다. 동일한 핵심 개념, 동일한 기호 표기법, 동일한 매개변수 범위, 동일한 색상 테마를 사용하십시오. 동영상 속에서 동적으로 변화하던 매개변수들은 웹 페이지에서 슬라이더 조작기가 되고, 동영상의 핵심 시각 마킹 또한 웹 페이지에 그려져야 합니다. 그래야 영상을 시청한 사용자가 웹 페이지에서 동일한 변화를 손수 재현해보며 학습할 수 있습니다.

기본적으로 `templates/interactive_template.html` 파일을 복사하여 작업하십시오. 본 가이드는 이 템플릿의 각 구성 요소와 작성 시 주의사항을 설명합니다.

---

## 1. 기술 스택 선정 (기본값 및 대안)

| 요구사항 | 기본 방안 | 대안 적용 시점 |
|------|----------|--------|
| 수식 렌더링 | **KaTeX** (CDN 방식, `$...$` 자동 렌더링) | 복잡한 수식 정렬/레이아웃이 요구될 시 MathJax로 변경 가능 |
| 커스텀 도형/애니메이션 | **`<canvas>` + 순수 Javascript** | 없음 |
| 함수 그래프 플로팅 | Canvas 직접 그리기, 또는 **function-plot / Plotly** (CDN) | 좌표축의 확대/축소 및 드래그 이동이 적극적으로 필요할 때 function-plot 사용 |
| 조작 컨트롤러 | 순수 HTML `<input type="range">` 슬라이더 + 수치 표시 | 없음 |

**의존성 최소화 규칙**: 순수 Canvas + KaTeX 만으로 구현 가능한 기능이라면 큰 외부 라이브러리를 임의로 포함시키지 마십시오. 모든 외부 라이브러리는 CDN을 통해 로드하고, 하나의 단일 HTML 파일로 조립해 전달합니다.

---

## 2. 파일 골격 (핵심 구조)

**레이아웃 규격 (기본값): 단일 열 중앙 정렬 Layout + 화면 중앙의 아담한 상호작용 영역 + 선(先) 조작, 후(後) 해설 구조.** 좌우 2단 레이아웃은 사용하지 마십시오.

```html
<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>주제명</title>
  <!-- KaTeX: 수식 라이브러리 -->
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16/dist/katex.min.css">
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16/dist/contrib/auto-render.min.js"></script>
  <style> /* §4 참고 */ </style>
</head>
<body>
  <div class="wrap">                       <!-- 중앙 정렬 컨테이너 max-width ~760px -->
    <header><h1>제목</h1><p>조작해 보기: …간단한 가이드 문구</p></header>

    <!-- 선 조작 영역: 중앙 정렬, 캔버스 최대 너비 ~420px -->
    <section class="stage">
      <canvas id="c"></canvas>
      <div class="controls"> 슬라이더 영역 </div>
      <div class="readout"> 실시간 수치 표시 (선택) </div>
    </section>

    <hr class="divider">

    <!-- 후 해설 영역 -->
    <section class="explain">
      <h2>원리 설명</h2>
      설명 문구 + 수식 ($...$ 기호로 감싸 작성)
    </section>
  </div>
  <script> /* §3 참고 */ </script>
</body>
</html>
```

---

## 3. 상호작용 3대 메커니즘: 매개변수 → draw() → 화면 갱신

핵심 패턴: **모든 가변적 수치는 상태 변수로 관리합니다. 조작 컨트롤러의 값이 바뀔 때마다 `draw()`를 호출합니다. `draw()` 내부에서는 매개변수 값을 읽고, 화면을 지운 뒤, 새로 그립니다.**

```js
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');

// 1) 매개변수 상태 관리 (슬라이더와 1대1 매핑)
const params = { a: 1, b: 0 };  // 예: y = a x + b

// 2) 고해상도(DPR) 대응 + 리사이징
function resize() {
  const dpr = window.devicePixelRatio || 1;
  const rect = cv.getBoundingClientRect();
  cv.width = rect.width * dpr;
  cv.height = rect.height * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  draw();
}

// 3) 좌표 변환: 수학적 데카르트 좌표 -> 픽셀 좌표 (원점을 캔버스 중심으로, y축 위 방향을 +로 설정)
function toPx(x, y, w, h, scale = 40) {
  return [w/2 + x*scale, h/2 - y*scale];
}

// 4) 렌더링 함수: 매개변수 읽기 -> 지우기 -> 좌표축 그리기 -> 그래프 그리기
function draw() {
  const w = cv.clientWidth, h = cv.clientHeight;
  ctx.clearRect(0, 0, w, h);
  drawAxes(w, h);
  ctx.beginPath();
  for (let px = 0; px <= w; px++) {
    const x = (px - w/2) / 40;
    const y = params.a * x + params.b;
    const [sx, sy] = toPx(x, y, w, h);
    px === 0 ? ctx.moveTo(sx, sy) : ctx.lineTo(sx, sy);
  }
  ctx.strokeStyle = '#5b9cff'; ctx.lineWidth = 2; ctx.stroke();
}

// 5) 슬라이더 바인딩 헬퍼
function bindSlider(id, key) {
  const el = document.getElementById(id);
  const out = document.getElementById(id + '-val');
  const update = () => { params[key] = parseFloat(el.value); out.textContent = el.value; draw(); };
  el.addEventListener('input', update); update();
}

window.addEventListener('resize', resize);
window.addEventListener('load', () => { resize(); bindSlider('a','a'); bindSlider('b','b'); });
```

슬라이더 조작부 HTML 예시:
```html
<label>기울기 a: <span id="a-val"></span>
  <input id="a" type="range" min="-5" max="5" step="0.1" value="1">
</label>
```

`drawAxes(w, h)` 함수는 상황에 맞게 직접 구현하여 캔버스 배경에 두 개의 옅은 회색 축선 및 그리드를 그리도록 합니다.

---

## 4. 스타일 가이드 및 사용성 (단일 열 중앙 정렬 레이아웃)

```css
:root { --bg:#0f1419; --fg:#e6e6e6; --accent:#5b9cff; --accent2:#ffd166; --muted:#9aa4b2; }
* { box-sizing: border-box; }
body { margin:0; font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
       background:var(--bg); color:var(--fg); line-height:1.7; }
.wrap { max-width:760px; margin:0 auto; padding:22px 20px 44px; }   /* 페이지 전체 중앙 정렬 */
header { text-align:center; margin-bottom:18px; }
header h1 { margin:0 0 .25rem; font-size:1.45rem; }
header p { color:var(--muted); margin:0; font-size:.92rem; }
/* 조작 영역: 중앙 배치 및 너비 제한 (캔버스 최대 너비 ~420px) */
.stage { max-width:420px; margin:0 auto; }
canvas { width:100%; aspect-ratio:1/1; background:#11161d; border:1px solid #222b36; border-radius:10px; display:block; }
.controls { margin-top:12px; }
.controls label { display:block; margin:8px 0 2px; color:var(--muted); font-size:.92rem; }
input[type=range]{ width:100%; accent-color:var(--accent); }
.readout { margin:12px auto 0; max-width:420px; text-align:center; color:var(--accent2); font-weight:600; }
/* 해설 영역: 조작 영역의 하단 배치 */
.divider { border:none; border-top:1px solid #222b36; margin:26px auto 0; max-width:680px; }
.explain { max-width:680px; margin:0 auto; }
.explain h2 { font-size:1.05rem; color:var(--muted); font-weight:600; margin:22px 0 6px; }
.explain p { margin:.55rem 0; }
.formula { background:#161c24; border:1px solid #222b36; border-radius:10px; padding:12px 16px; margin:12px 0; }
.katex { font-size:1.05em; }
```

주요 규칙:
- **단일 열 정렬**: `.wrap` 가로 제한폭을 제한하고 `margin: 0 auto`를 선언합니다. 절대 좌우 분할 칼럼을 짜지 마십시오.
- **아담한 가로폭의 상호작용 존**: `.stage` 최대 너비를 `max-width: ~420px`로 제약하고 중앙 배치합니다. 캔버스가 전체 화면을 과도하게 뒤덮어선 안 됩니다.
- **선(先) 조작, 후(後) 해설**: HTML 구조 흐름은 반드시 header → stage (조작) → explain (해설)이어야 합니다.
- 캔버스는 스타일 상 `width: 100%` + `aspect-ratio`를 지니고, 내부 스크립트에서는 §3의 `resize()` 헬퍼를 결합해 물리 픽셀 해상도를 맞춥니다.
- 어두운 배경 + 높은 대비를 지향하며, 기본 글자는 `--fg`, 부차적인 메타 텍스트는 `--muted`를 지정합니다.

---

## 5. 수식 렌더링 (KaTeX)

일반 문장 내에 인라인으로 `$a^2+b^2=c^2$`를 적거나 독립 블록 `$$...$$`을 기재하면 로드 완료 시점에 다음과 같이 파싱되어 자동 변환됩니다.
```js
window.addEventListener('load', () => {
  renderMathInElement(document.body, {
    delimiters: [{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}]
  });
});
```
(제공된 템플릿에 해당 코드가 기본 포함되어 있습니다.) 주의사항: `renderMathInElement` 함수는 `auto-render` 확장 스크립트가 완전히 로딩(`defer` 속성 적용)된 이후에 실행되어야 하므로 `load` 이벤트 내부에서 호출하는 것이 가장 권장됩니다.

---

## 6. 상호작용 설계 권장 사항

- **가장 핵심적인 조작 1개**를 완벽하게 구동시키는 것이 다채롭고 잡다한 컨트롤 5개를 덧붙이는 것보다 낫습니다. 제일 핵심이 되는 제어 매개변수를 슬라이더로 연계하고 그에 반응하는 실시간 캔버스 재랜더링 상태를 확인하십시오.
- 조작기 옆에 실시간 변수값을 수치 텍스트로 보조 출력합니다. 주요 계산값의 경우 KaTeX 표현식을 변형해 실시간 연산 결과를 보여주도록 연동하면 더욱 좋습니다.
- 극단적인 입력을 방어하십시오: 슬라이더의 `min/max/step` 한계를 명확히 하고, `draw()` 함수 내에서 0으로 나누기 연산이나 범위를 초과하는 좌표 연산에 예외 조치를 둡니다.
- 자주 분석되는 대표 매개변수 설정 상황을 유도하기 위해 특정 상태 세팅값으로 즉시 스킵 가능한 프리셋 버튼을 가미하는 것을 추천합니다 (예: "접선 상황 조율" 버튼).
- 시간에 따른 애니메이션 묘사가 필요한 경우 "재생" 버튼을 제작하고 `requestAnimationFrame` 루프를 사용해 특정 시간 독립 변수를 갱신하게 구현합니다.

---

## 7. 검증: 비시각 환경에서의 자동 유효성 확인

**코딩을 마치면 즉시 `check_web.py`를 작동하십시오. "눈으로 인지하기 어려운" 스크립트 결함이나 레이아웃 규칙 이탈을 텍스트로 명료하게 요약해 줍니다:**
```bash
python3 .cursor/skills/math-explainer/scripts/check_web.py <주제>/index.html
```
반드시 `[PASS]`(경고 제외 에러 0개) 상태여야 합니다. 이 유효성 체커는 다음 요소들을 체크합니다: 수식 달러($) 기호 매칭, KaTeX 라이브러리 호출 누락 여부, `getElementById` 대상 매칭 유무, 슬라이더 인풋 이벤트 수신 바인딩 여부, canvas 그리기 드로잉 흐름 성립 여부, 구조(단일 열 정렬 및 조작 영역의 선배치) 만족 여부, (Node가 실행 가능한 OS 환경인 경우) 자바스크립트 기본 구문 오류 검사. 오류 발생 시 메시지를 읽고 0개가 될 때까지 수정해 나갑니다.

수동 및 시각 교차 검사 리스트 (선택 항목):
```
- [ ] 단일 .html 파일로 제작되어 더블클릭 시 오프라인 환경에서도 열리는지 확인 (외부 CDN 이용)
- [ ] 수식이 정상 변환되었고 깨진 수식 태그가 그대로 방치되어 있지 않은지 검사, 슬라이더 조작 시 캔버스가 버벅임 없이 즉시 재렌더링되는지 확인
- [ ] 브라우저 뷰포트 크기를 극단적으로 늘이거나 모바일 가로 너비로 줄였을 때 캔버스 그래픽 및 컨트롤 박스가 이탈하지 않고 고해상도를 유지하는지 확인
- [ ] 가질 수 있는 극단 매개변수 값을 인가했을 때 캔버스 경계를 넘어 점이 탈출하거나 연산 오류가 찍히지 않는지 검사
```
시각적 검증 기능이 가능한 CLI 터미널 환경이라면 브라우저 명령어를 쳐서 수동 확인할 수 있고, **어려운 경우엔 `check_web.py` 의 `[PASS]` 확인 문구만 획득하면 인도 가능한 품질로 판단합니다.**
