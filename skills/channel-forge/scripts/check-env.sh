#!/usr/bin/env bash
# Report what this skill can and cannot do in the current environment.
set -u

echo "channel-forge environment check"
echo "--------------------------------"

report() {
  printf "%-22s " "$1"
  shift
  if "$@" >/dev/null 2>&1; then echo "ok"; else echo "MISSING"; fi
}

report "python3" python3 --version
report "channel-forge" python3 -m pipeline.cli --version
report "ffmpeg" python3 -c "from pipeline.media import ffmpeg_path; ffmpeg_path()"
report "ffprobe" bash -c "command -v ffprobe"
report "yt-dlp" python3 -c "from pipeline.ingest import ytdlp_available; assert ytdlp_available()"
report "Pillow" python3 -c "import PIL"
report "PyYAML" python3 -c "import yaml"

printf "%-22s " "YOUTUBE_API_KEY"
[ -n "${YOUTUBE_API_KEY:-}" ] && echo "set" || echo "not set (research uses fixtures)"

printf "%-22s " "LLM_MODEL"
[ -n "${LLM_MODEL:-}" ] && echo "set" || echo "not set (outline only, no script)"

printf "%-22s " "LLM_VISION_MODEL"
[ -n "${LLM_VISION_MODEL:-}" ] && echo "set" || echo "not set (metrics only, no vision reads)"

echo
echo "A missing tool is not a blocker: say which stage is reduced and continue."
