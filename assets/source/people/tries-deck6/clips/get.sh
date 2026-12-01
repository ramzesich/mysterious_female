# name job frames: frames 0..N of a PixMiniMax job (0 is the input frame)
n=$1; j=$2; k=$3; mkdir -p $n
for i in $(seq 0 $k); do curl -sS -o "$n/$i.png" "https://api.pixellab.ai/mcp/images/$j/download?index=$i"; done
