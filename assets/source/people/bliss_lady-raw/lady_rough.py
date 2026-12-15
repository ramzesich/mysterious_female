from PIL import Image, ImageDraw
s=Image.open('gen/seats-s11.png').convert('RGBA').crop((2,5,72,40)); s=s.crop(s.getbbox()); print(s.size)
W,H=84,72; g=Image.new('RGBA',(W,H)); X=(W-s.width)//2; g.paste(s,(X,H-2-s.height),s); g.save('sofa-set.png')
d=ImageDraw.Draw(g); f=H-3; cx=X+45
G=(34,140,92); G2=(24,104,70); SK=(240,188,158); R=(176,52,38)
d.rectangle((cx-7,f-36,cx+7,f-15),fill=G)                                # body
d.polygon([(cx-9,f-19),(cx+9,f-19),(cx+13,f-10),(cx-8,f-9)],fill=G2)      # lap
d.line((cx-3,f-10,cx-4,f-2),fill=SK,width=4); d.line((cx+8,f-11,cx-2,f-8),fill=SK,width=4); d.line((cx+9,f-11,cx+13,f-4),fill=SK,width=4)
d.rectangle((cx-7,f-1,cx-1,f),fill=(40,30,36)); d.rectangle((cx+11,f-4,cx+17,f-2),fill=(40,30,36))
d.line((cx-8,f-33,cx-13,f-23),fill=SK,width=4); d.line((cx-13,f-23,cx-5,f-18),fill=SK,width=4)
d.line((cx+8,f-33,cx+13,f-26),fill=SK,width=4); d.line((cx+13,f-26,cx+15,f-32),fill=SK,width=3)
d.polygon([(cx+11,f-40),(cx+19,f-40),(cx+15,f-35)],fill=(214,236,226)); d.line((cx+15,f-35,cx+15,f-31),fill=(230,236,240))
d.ellipse((cx-8,f-52,cx+8,f-36),fill=R); d.rectangle((cx-2,f-48,cx+7,f-38),fill=SK)
g.save('lady-rough.png'); z=Image.new('RGB',(W*7,H*7),(54,38,60)); q=g.resize((W*7,H*7),0); z.paste(q,(0,0),q); z.save('lady-rough-7x.png')
