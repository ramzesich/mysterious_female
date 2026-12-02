# fetch.sh <folder> <job>: the 17 frames of a PixMiniMax job (0 is the input), waiting while it is still being made
d=$1; j=$2; mkdir -p "$d"
until [ "$(curl -sS -o "$d/f16.png" -w "%{http_code}" "https://api.pixellab.ai/mcp/images/$j/download?index=16")" = 200 ]; do sleep 10; done
for i in $(seq 0 16); do curl -sS -o "$d/f$(printf %02d $i).png" "https://api.pixellab.ai/mcp/images/$j/download?index=$i"; done
echo "$d done"
