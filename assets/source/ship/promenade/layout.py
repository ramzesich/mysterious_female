# Where everything new stands along the whole promenade and walkway, and the rule check against all that is there.
import json, os
P=os.environ['LOCALAPPDATA']+'/Temp/bumbusik-npc/prom/'
BOATS=[(5462,'lifeboat'),(6048,'rescue'),(7344,'lifeboat'),(7949,'lifeboat'),(8477,'lifeboat'),(10046,'tender'),(10555,'tender'),(11059,'lifeboat')]
HOOK={'lifeboat':(71,364),'tender':(40,357),'rescue':(50,201)}
OPEN=(6048,10656)                                   # the promenade's open part; its ends are walled
COLUMNS=[6010,6374,6787,7310,7925,9067,9307,9888,10536,11003]
LADDERS=[6488,10504]
HEADS=[x+h for x,k in BOATS for h in HOOK[k]]        # a head under deck 8 at every hook
# (the legs: the big boats' only, and only where the promenade is open; over its walled ends they stand on that wall's top,
# and the light rescue boats hang from the deck over them, as the drill's does)
LEGS=[x+h for x,k in BOATS if k!='rescue' for h in HOOK[k] if OPEN[0]<x+h<OPEN[1]]
OVALS=[7963,8093,8610,9773,10144,10238]
STATIONS=[(7560,'B'),(8136,'C'),(8712,'D'),(10344,'E')]
HOSES=[7030,9560]; VENTS=[6840,8960]; RACKS=[6842,9912]
near=lambda x,xs,d: any(abs(x-v)<d for v in xs)
BRACKETS=[x for x in range(4824+96*5,11560,96) if not near(x,LEGS,24) and not near(x,LADDERS,28) and not near(x,COLUMNS,16) and not near(x,[s for s,_ in STATIONS],24)]
WPOSTS=[x for x in range(4824+480,11560,48) if not near(x,COLUMNS,9)]
PPOSTS=[x for x in range(6048,10657,48) if not near(x,COLUMNS,9)]
CLIPS=[x for x in range(6104,10640,64) if not near(x,LEGS,16) and not near(x,LADDERS,20) and not near(x,COLUMNS,10) and not 6390<x<6790]
# what is there already and goes a little aside: (picture, its x now) -> its x then
MOVES={('lamp-oval',10378):10284,('lamp-oval',8794):8776,('gull-perched',10070):10181}
def rings():
    doors=[5816,7112,8264,9416]; out=[]
    for rx in range(6048+24+4*48,10656-48,12*48):
        x=rx
        while any(abs(x-d)<60 for d in doors) or near(x,LEGS,40): x+=48
        out.append(x)
    return out
RINGS=rings()
def new_boxes():
    b=[]
    for x in LEGS: b+=[('davit leg',x-9,1156,x+9,1212),('davit leg, its foot',x-15,1212,x+15,1247),('davit plinth',x-19,1247,x+19,1280)]
    for x in OVALS: b.append(('porthole',x-21,1173,x+21,1228))
    for x,l in STATIONS: b.append((f'station {l}',x-16,1142,x+16,1176))
    for x in HOSES: b.append(('hose box',x,1232,x+24,1262))
    for x in VENTS: b.append(('vent',x,1176,x+34,1198))
    for x in RACKS: b.append(('life rafts',x-6,1074,x+122,1131))
    for x in LADDERS: b.append(('ladder',x-12,1142,x+12,1280))
    for x in COLUMNS: b.append(('column',x-9,1008,x+9,1280))
    for x in BRACKETS: b.append(('bracket',x-5,1141,x+5,1154))
    for x in RINGS: b.append(('life ring',x-13,1252,x+13,1278))
    return b
def old_boxes():
    th=json.load(open(P+'things.json')); b=[]
    for t,k,f,x,y,w,h,d,v in th:
        if k in('her','tarp-gag','flash-glow') or f=='life-ring' or t=='Ellipse' or k in ('lifeboat','tender','lifeboat-round','rescue-boat') or k.startswith(('room-','thumb-','book')) or 'hatch' in f or 'shop-rack' in f or 'shop-rack' in k: continue
        if k=='people': x+=22; w=36; y+=18; h-=18
        if k=='drill': x+=10; w-=20; y+=30; h-=30
        x=MOVES.get((f,x),x); b.append((f or k,x,y,x+w,y+h))
    return b
OK={('reader','ladder')}                            # the card reader by its ladder
def check(gap=4):
    bad=[]; n=new_boxes(); o=old_boxes()
    hit=lambda a,b,g: a[1]-g<b[3] and b[1]-g<a[3] and a[2]<b[4] and b[2]<a[4]
    for i,a in enumerate(n):
        for b in n[i+1:]:
            if a[0].split(',')[0].split()[0]==b[0].split()[0]=='davit': continue
            if hit(a,b,gap): bad.append((a,b))
        for b in o:
            if (b[0],a[0]) in OK: continue
            if hit(a,b,gap): bad.append((a,b))
    return bad
if __name__=='__main__':
    print('legs',LEGS); print('rings',RINGS)
    for a,b in check(): print(a[0],a[1:],'|',b[0],b[1:], round((b[1]-480)/48,1))
