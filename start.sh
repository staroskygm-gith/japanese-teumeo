#!/bin/sh
# 맥과 같은 와이파이의 휴대폰에서 열 수 있게 실행
cd "$(dirname "$0")"
echo "맥:     http://localhost:8765"
echo "휴대폰: http://$(ipconfig getifaddr en0 || ipconfig getifaddr en1):8765"
exec python3 -m http.server 8765 -d public
