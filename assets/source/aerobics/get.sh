# get.sh <name> <job>: a job's picture into tries/
curl -sSL -A "Mozilla/5.0" -o "$(dirname "$0")/tries/$1.png" "https://api.pixellab.ai/mcp/images/$2/download"; echo "$1 $2" >> "$(dirname "$0")/jobs.txt"
