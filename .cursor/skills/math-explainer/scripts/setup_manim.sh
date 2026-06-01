#!/usr/bin/env bash
# Manim 실행 환경 설치 (멱등성 보장: 이미 설치된 경우 건너뜀). 주로 macOS를 타겟팅하며 Linux도 대략 호환됩니다.
# 사용법: bash setup_manim.sh
set -u

say()  { printf "\033[1;34m[setup]\033[0m %s\n" "$*"; }
ok()   { printf "\033[1;32m[ ok ]\033[0m %s\n" "$*"; }
warn() { printf "\033[1;33m[warn]\033[0m %s\n" "$*"; }

OS="$(uname -s)"

# 1) ffmpeg —— Manim 합성에 필수적
if command -v ffmpeg >/dev/null 2>&1; then
  ok "ffmpeg가 이미 설치되어 있습니다: $(ffmpeg -version 2>/dev/null | head -n1)"
else
  say "ffmpeg를 찾을 수 없습니다. 설치를 시도합니다..."
  if [ "$OS" = "Darwin" ] && command -v brew >/dev/null 2>&1; then
    brew install ffmpeg
  elif command -v apt-get >/dev/null 2>&1; then
    sudo apt-get update && sudo apt-get install -y ffmpeg
  else
    warn "ffmpeg를 자동으로 설치할 수 없습니다. 수동으로 설치한 후 다시 시도하십시오 (mac: brew install ffmpeg)."
  fi
fi

# 1.5) 시스템 네이티브 라이브러리 —— pip로 pycairo / manimpango를 빌드하기 위해 필수적입니다 (없으면 "cairo ... NO / pkg-config NO" 에러 발생).
#      이 부분은 macOS/Linux에서 manim 설치 시 가장 자주 실패하는 원인이므로 반드시 먼저 설치해야 합니다.
say "manim에 필요한 시스템 네이티브 라이브러리(cairo / pango / pkg-config) 검사 중..."
if [ "$OS" = "Darwin" ]; then
  if command -v brew >/dev/null 2>&1; then
    for pkg in pkg-config cairo pango; do
      if brew list "$pkg" >/dev/null 2>&1; then
        ok "$pkg 가 이미 설치되어 있습니다"
      else
        say "brew install $pkg 실행 중..."
        brew install "$pkg"
      fi
    done
  else
    warn "Homebrew를 찾을 수 없습니다. brew를 먼저 설치한 후 수동으로 설치하십시오: brew install pkg-config cairo pango"
  fi
elif command -v apt-get >/dev/null 2>&1; then
  say "apt-get을 통해 build-essential / cairo / pango / pkg-config 설치 중..."
  sudo apt-get update && sudo apt-get install -y \
    build-essential python3-dev libcairo2-dev libpango1.0-dev pkg-config
else
  warn "알 수 없는 운영체제: cairo, pango, pkg-config 개발 라이브러리를 직접 설치한 후 다시 시도해 주십시오."
fi

# 2) Python 가상환경(venv) —— uv 패키지 매니저(Manim 공식 추천)를 우선 사용하고, 없으면 내장 venv를 사용합니다.
PROJ_ENV_DIR="${MANIM_VENV:-$HOME/.cache/manim-explainer-venv}"
if command -v uv >/dev/null 2>&1; then
  say "uv가 감지되었습니다. uv를 사용하여 가상환경을 생성하거나 재사용합니다: $PROJ_ENV_DIR"
  uv venv "$PROJ_ENV_DIR" >/dev/null 2>&1 || true
  # shellcheck disable=SC1091
  source "$PROJ_ENV_DIR/bin/activate"
  uv pip install --upgrade manim fonttools
else
  say "uv를 찾을 수 없습니다. python3 venv를 사용합니다: $PROJ_ENV_DIR"
  python3 -m venv "$PROJ_ENV_DIR"
  # shellcheck disable=SC1091
  source "$PROJ_ENV_DIR/bin/activate"
  python -m pip install --upgrade pip >/dev/null
  python -m pip install --upgrade manim fonttools
fi

# 3) manim 검증
if python -c "import manim" >/dev/null 2>&1; then
  ok "manim 설치 성공: $(python -c 'import manim;print(manim.__version__)')"
else
  warn "manim 임포트에 실패했습니다. 위의 pip 오류 출력을 확인하십시오."
fi

# 4) LaTeX (선택 사항) —— MathTex/Tex를 통한 고품질 수식 표현이 필요할 때만 필요합니다.
if command -v latex >/dev/null 2>&1; then
  ok "LaTeX를 사용할 수 있습니다. MathTex/Tex 클래스를 지원합니다."
else
  warn "LaTeX를 찾을 수 없습니다 (선택 사항). LaTeX 없이 수식을 작성할 때는 Text 클래스를 사용하십시오 (manim-guide 참조)."
  warn "고품질 수식이 필요한 경우: macOS의 경우 'brew install --cask mactex-no-gui' 또는 용량이 더 작은 'brew install --cask basictex'를 설치해 주십시오."
fi

cat <<EOF

------------------------------------------------------------
환경 설정 완료. 동영상 렌더링 시 render.sh를 사용해 주십시오 (동일한 가상환경을 자동으로 활성화합니다).
가상환경 위치: $PROJ_ENV_DIR
수동으로 활성화하려면: source "$PROJ_ENV_DIR/bin/activate"
------------------------------------------------------------
EOF
