# getclip.sh <name> <job> <last index>: a clip's frames into tries/<name>/<n>.png
D="$(dirname "$0")/tries/$1"; mkdir -p "$D"; for i in $(seq 0 $3); do curl -sSL -A "Mozilla/5.0" -o "$D/$i.png" "https://api.pixellab.ai/mcp/images/$2/download?index=$i"; done; echo "$1 $2" >> "$(dirname "$0")/jobs.txt"
