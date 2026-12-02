# fetch8.sh <folder> <job>: the 9 frames of an 8-frame PixMiniMax job (0 is the input), waiting while it is being made
d=$1; j=$2; mkdir -p "$d"
until [ "$(curl -sS -o "$d/8.png" -w "%{http_code}" "https://api.pixellab.ai/mcp/images/$j/download?index=8")" = 200 ]; do sleep 10; done
for i in $(seq 0 8); do curl -sS -o "$d/$i.png" "https://api.pixellab.ai/mcp/images/$j/download?index=$i"; done
echo "$d done"
