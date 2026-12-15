from PIL import Image
R='assets/source/people/barwaitress-raw/'
s=Image.new('RGB',(1600,1390),(74,44,34))
for k,(n,f) in enumerate((('kick-mugs',5),('kick-mugs',10),('kick-mugs',11),('kick-mugs',12),('kick-mugs',13),('blow-mugs',4),('blow-mugs',8),('kick',4))):
    i=Image.open(f'{R}clips/{n}/{f}.png').crop((26,22,82,88)).resize((392,462),0); s.paste(i,((k%4)*400,(k//4)*470),i)
for k in range(17):
    i=Image.open(f'{R}tries/polish1/{k}.png').convert('RGBA').crop((34,24,62,60)).resize((168,216),0); s.paste(i,((k%9)*176,945+(k//9)*220),i)
s.save('docs/part-11-round-3/deck11/wt-close.png')
