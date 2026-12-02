# the eight new sitters (2026-12-02), new-11 to new-18, waiting while each is made
i=11
for j in 63b6a246-96c9-4cdc-ba0a-d3d3954700db 1f62ffdf-49f4-4ace-a86b-1cc82f9108c2 b7c3c364-da74-42f2-acbc-7947e70a8f8f 030d75c2-4cae-45bd-846f-cc14a4d81ccc 12c89231-587f-4216-952c-a7b9a77ff94d 3009c3f8-5e15-4acc-8e8b-05a081139b5d 19946a77-4ae9-4bee-a065-8fd2353c95be 4228a8e2-d103-4985-83ad-f2c8a71e624b; do
  until [ "$(curl -sS -o "new-$i.png" -w "%{http_code}" "https://api.pixellab.ai/mcp/images/$j/download")" = 200 ]; do sleep 10; done
  i=$((i+1))
done
echo done
