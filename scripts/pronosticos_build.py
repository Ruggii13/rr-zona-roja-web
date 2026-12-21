# Genera pronosticos.json a partir de pronosticos/canal.json y apuestas.csv. M = apuesta (fecha|evento) -> post ancla del canal, revisado a mano.
import json,csv,sys,re
from PIL import Image,ImageChops,ImageStat
canal={x['id']:x for x in json.load(open('pronosticos/canal.json'))}
rows=list(csv.DictReader(open('apuestas.csv',encoding='utf-8')))
M={ # fecha|evento -> post ancla
'2026-10-27|Las palmas':27,'2026-10-29|Huesca':31,'2026-10-30|Villareal +1,5 goles':33,
'2026-10-31|At Madrid':37,'2026-10-31|Chealse':38,'2026-10-31|Celta o empate':41,'2026-11-01|Valencia o empate':43,
'2026-11-03|PSG':45,'2026-11-04|Manchester city':49,'2026-11-05|Handicap getafe':53,'2026-11-06|Alaves 1 gol':59,
'2026-11-07|1 gol Celta fortuna':63,'2026-11-07|Español depor un gol LIVE':67,'2026-11-07|Athletic Club':69,
'2026-11-08|Betis':73,'2026-11-08|Real Sociedad':76,'2026-11-08|Villareal':79,'2026-11-08|Barcelona':81,
'2026-11-10|hp +7,5 tavernes':92,'2026-11-12|Albacete':109,'2026-11-12|Betis LIVE':113,'2026-11-12|Burgos o empate':107,
'2026-11-13|Burgos un gol LIVE':121,'2026-11-14|Sporting o empate':130,'2026-11-15|Eibar':135,'2026-11-16|Albacete':145,
'2026-11-18|Reus o empate':153,'2026-11-20|At Club Bilbao':160,'2026-11-21|Depor o empate':165,'2026-11-21|Granada o empate':165,
'2026-11-21|Betis empate no valido':170,'2026-11-21|Madrid Live':174,'2026-11-22|Barça Live':183,'2026-11-22|Real Sociedad':180,
'2026-11-22|Real Sociedad o empate':187,'2026-11-22|Eibar':190,'2026-11-22|Albacete o empate':195,'2026-11-23|Almeria':203,
'2026-11-24|Feyenoor Oporto +2,5 goles':208,'2026-11-25|Villarreal sin empate':213,'2026-11-25|PSG':217,
'2026-11-25|Sporting Portugal o empate':215,'2026-11-25|Lille o empate':219,'2026-11-26|Celtic Fc':227,
'2026-11-27|Levante Racing +2.5 goles y ambos marcan':234,'2026-11-28|Betis':241,'2026-11-28|Bilbao':244,'2026-11-28|Eibar':246,
'2026-11-28|Madrid Live':248,'2026-11-29|Osasuna 1 gol':252,'2026-11-29|Castellon 1 gol':255,'2026-11-29|Villarreal':258,
'2026-11-30|Español hp asiatico 0 + ambos amarilla':268,'2026-11-30|Ambos marcan Oviedo - Celta fortuna':270,
'2026-12-01|Racing o empate LIVE':282,'2026-12-01|Girona Clasifica':276,'2026-12-01|Elche Clasifica':279,'2026-12-01|Betis LIVE':285,
'2026-12-02|Barça-At. Madrid ambos marcan':294,'2026-12-03|Malaga se clasifica':299,'2026-12-04|Alaves gana una mitad':304,
'2026-12-05|Racing-Depor +2,5 goles':309,'2026-12-05|Real Sociedad o empate':318,'2026-12-05|Barcelona celta ambos marcan':321,
'2026-12-06|Osasuna Elche ambos marcan LIVE':331,'2026-12-06|Madrid':328,'2026-12-06|Castellon Almeria +0,5 goles LIVE':335,
'2026-12-06|Bilbao Madrid +2,5 goles':338,'2026-12-06|Valencia o empate y ambos no marcan':346,'2026-12-06|Valencia':346,
'2026-12-06|Betis +0,5 goles':349,'2026-12-07|Sevilla + 2 amarillas':360,'2026-12-08|Villarreal':370,'2026-12-08|Joan Garcia 3 paradas':367,
'2026-12-09|Betis o empate':378,'2026-12-09|At Madrid':382,'2026-12-10|OM - Celta +2,5 goles':389,
'2026-12-10|Bournemouth + Real Sociedad':393,'2026-12-10|Monaco hp +1,5 LIVE':396,'2026-12-10|Real Sociedad LIVE':400,
'2026-12-11|Almeria':413,'2026-12-12|Levante o empate':420,'2026-12-12|Malaga - Barcelona +3,5 goles':425,
'2026-12-12|Betis -Racing ambos marcan LIVE':430,'2026-12-13|Eibar':435,'2026-12-13|At Madrid LIVE':439,'2026-12-13|Real Sociedad':444,
'2026-12-13|Real Sociedad - Getafe ambos marcan no':447,'2026-12-14|Celta empate no valido':459,'2026-12-15|Villarreal':474,
'2026-12-15|Ambos marcan zaragoza barca':477,'2026-12-16|Girona - Alaves 9 corners':485,'2026-12-16|Albacete + Real sociedad clasifica':488,
'2026-12-17|Bilbao':496}
keys={r['fecha']+'|'+r['evento'] for r in rows}
assert set(M)<=keys,set(M)-keys; print('sin pronóstico:',keys-set(M))
ref=Image.open('pronosticos/img/218-0.jpg').convert('L').resize((32,18))
def banner(f):
    im=Image.open(f).convert('L').resize((32,18))
    return ImageStat.Stat(ImageChops.difference(im,ref)).mean[0]<18
ids=sorted(canal)
out=[]
for k,a in M.items():
    f,e=k.split('|',1); x=canal[a]; imgs=list(x['fotos']); i=ids.index(a)
    j=i-1
    while j>=0 and not canal[ids[j]]['texto'] and len(imgs)<4:
        imgs=canal[ids[j]]['fotos']+imgs; j-=1
    imgs=[g for g in dict.fromkeys(imgs) if not banner(g)]
    t=x['texto']
    st=re.search(r'stake\s*(\d+(?:[.,]\d+)?)',t,re.I)  # stake de Telegram (unidades); sin él, la web usa stake € / 100
    t=re.split(r'\n\s*(?:🏠|🔞)',t)[0].strip()  # análisis sin pie de casa/advertencia
    out.append(dict(fecha=f,evento=e,post=a,**({'stake':float(st[1].replace(',','.'))} if st else {}),texto=t,imagenes=imgs))
# Solo la captura de la apuesta (decisión de Roger 20/12/2026): una imagen; correcciones revisadas a mano.
FIX={'2026-11-10|hp +7,5 tavernes':(None,'pronosticos/img/91-0.jpg'),
'2026-11-21|Depor o empate':(None,'pronosticos/img/165-0.jpg'),'2026-11-21|Granada o empate':(None,'pronosticos/img/165-1.jpg'),
'2026-12-06|Valencia':(None,'pronosticos/img/345-0.jpg'),'2026-12-07|Sevilla + 2 amarillas':(None,'pronosticos/img/360-0.jpg'),
'2026-12-11|Almeria':(410,'pronosticos/img/409-0.jpg'),'2026-12-13|At Madrid LIVE':(438,'pronosticos/img/437-0.jpg')}
for z in out:
    k=z['fecha']+'|'+z['evento']
    if k in FIX:
        if FIX[k][0]: z['post']=FIX[k][0]
        z['imagenes']=[FIX[k][1]]
    else: z['imagenes']=z['imagenes'][:1]
out.sort(key=lambda z:(z['fecha'],z['post']))
json.dump(out,open('pronosticos.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
used={g for z in out for g in z['imagenes']}
print(len(out),'entradas', sum(1 for z in out if not z['imagenes']),'sin imagen', sum(1 for z in out if not z['texto']),'sin texto', len(used),'imágenes')
