#!/usr/bin/env bash
# 표준 렌더링 래퍼: setup으로 생성된 가상환경을 자동으로 활성화하고 지정된 Scene을 렌더링한 뒤 결과물 경로를 출력합니다.
#
# 사용법:
#   bash render.sh <scene.py> <SceneName> [quality]
#
# quality:
#   s  -> 마지막 프레임만 PNG로 렌더링 (가장 빠름, 레이아웃 자가 검사용. 시각 점검 시 이 이미지 확인)
#   l  -> 480p15  저화질 드래프트
#   m  -> 720p30  중화질 드래프트 (기본값)
#   h  -> 1080p60 고화질 최종본
#   k  -> 2160p60 4K (매우 느림, 주의)
#
# 예:
#   bash render.sh scene.py Intro s     # 레이아웃 먼저 확인
#   bash render.sh scene.py Intro m     # 드래프트 동영상 생성
set -u

if [ "$#" -lt 2 ]; then
  echo "사용법: bash render.sh <scene.py> <SceneName> [s|l|m|h|k]"
  exit 2
fi

FILE="$1"; SCENE="$2"; Q="${3:-m}"

if [ ! -f "$FILE" ]; then
  echo "파일을 찾을 수 없습니다: $FILE"
  exit 2
fi

# scene 파일이 있는 디렉터리로 이동하여 렌더링을 진행합니다. 이렇게 하면 media/ 출력이
# 항상 scene.py 바로 옆에 생성되므로 어디서 이 스크립트를 호출하든 올바르게 작동합니다.
FILE_DIR="$(cd "$(dirname "$FILE")" && pwd)"
FILE_BASE="$(basename "$FILE")"
cd "$FILE_DIR" || { echo "디렉터리 $FILE_DIR 로 이동할 수 없습니다"; exit 2; }

# setup_manim.sh에 의해 생성된 가상환경이 존재하면 활성화합니다.
PROJ_ENV_DIR="${MANIM_VENV:-$HOME/.cache/manim-explainer-venv}"
if [ -f "$PROJ_ENV_DIR/bin/activate" ]; then
  # shellcheck disable=SC1091
  source "$PROJ_ENV_DIR/bin/activate"
fi

if ! command -v manim >/dev/null 2>&1 && ! python -c "import manim" >/dev/null 2>&1; then
  echo "manim을 찾을 수 없습니다. 먼저 setup_manim.sh를 실행하십시오."
  exit 2
fi
MANIM="manim"
command -v manim >/dev/null 2>&1 || MANIM="python -m manim"

case "$Q" in
  s) FLAGS="-s -qm"; KIND="still(PNG)";;
  l) FLAGS="-ql";    KIND="video 480p";;
  m) FLAGS="-qm";    KIND="video 720p";;
  h) FLAGS="-qh";    KIND="video 1080p";;
  k) FLAGS="-qk";    KIND="video 4K";;
  *) echo "알 수 없는 화질 옵션 '$Q' (s/l/m/h/k 중 하나 사용)"; exit 2;;
esac

echo "==> 렌더링 중: $SCENE ($KIND) @ $FILE_DIR ..."
# shellcheck disable=SC2086
$MANIM $FLAGS "$FILE_BASE" "$SCENE"
RC=$?
if [ "$RC" -ne 0 ]; then
  echo "렌더링 실패 (반환 코드 $RC). 위의 오류 메시지를 확인하고 references/manim-guide.md의 '자주 발생하는 오류 신속 해결 표'를 참조하십시오."
  exit "$RC"
fi

# 최신 결과물 찾기 (find로 재귀 검색, 가장 안정적임) 후 절대 경로 출력
newest() { find "$1" -type f -name "$2" -print0 2>/dev/null | xargs -0 ls -t 2>/dev/null | head -n1; }

if [ "$Q" = "s" ]; then
  OUT=$(newest media/images "*.png")
  [ -n "${OUT:-}" ] && OUT="$FILE_DIR/${OUT#./}"
  echo "✅ 정적 프레임 PNG: ${OUT:-찾을 수 없음, $FILE_DIR/media/images/ 폴더를 확인하십시오.}"
  echo "   다음 단계: 이 PNG 이미지를 열어 겹침/화면 이탈이 없는지, 글자가 선명하고 정렬이 바른지 확인하십시오."
else
  OUT=$(newest media/videos "*.mp4")
  if [ -n "${OUT:-}" ] && [ -s "$OUT" ]; then
    # 사용자가 쉽게 찾을 수 있도록 완성된 영상을 주제 폴더 루트(index.html과 나란히)로 복사합니다.
    cp -f "$OUT" "$SCENE.mp4"
    echo "✅ 최종 완성 비디오 (쉽게 찾을 수 있도록 프로젝트 루트에 복사됨):"
    echo "   $FILE_DIR/$SCENE.mp4  ($(du -h "$SCENE.mp4" | cut -f1))"
    echo "   (media/ 폴더 밑의 Manim 원본 중간 결과물은 무시해도 무방합니다.)"
  else
    echo "⚠️ MP4 비디오를 찾을 수 없습니다. $FILE_DIR/media/videos/ 디렉터리를 확인하십시오."
  fi
fi
