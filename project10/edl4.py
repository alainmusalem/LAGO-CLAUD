# Lista de edición — "5 HÁBITOS DE DINERO" (monólogo). Tiempos en segundos del material original (30 fps)
# Toma base 75732; frases sueltas de la toma 75542 donde la otra toma tiene un lapsus
# (en 75732: "aplica las reglas…" y falta "tus ingresos" en "el día que recibas tus ingresos, separa…").
SPEED=1.1
FPS=30
# (toma, inicio de voz [energía], fin de voz [energía], inicio de la 1ª palabra [Whisper])
UNITS=[
 ('75732',1.70,8.34,1.36),   # gancho
 ('75732',9.08,10.28,9.20),  # Hábito número 1
 ('75732',10.64,13.06,10.94),# Revisa tus gastos una vez por semana
 ('75732',13.60,19.74,13.78),# No necesitas dedicarle horas. Con 10 minutos…
 ('75542',19.58,23.20,19.64),# Hábito número 2. Aplica la regla de las 48 horas (toma 75542)
 ('75732',24.94,32.68,24.96),# Antes de comprar… espérate dos días. Te sorprendería…
 ('75732',33.20,36.72,33.30),# Hábito número 3. Construye un fondo de emergencia
 ('75732',37.10,43.80,37.22),# Empieza con una cantidad pequeña…
 ('75732',44.22,47.56,44.32),# porque una emergencia…
 ('75732',48.20,51.50,48.22),# Hábito número 4. Automatiza tu ahorro
 ('75542',51.52,56.28,51.60),# El día que recibas tus ingresos, separa una cantidad… (toma 75542)
 ('75732',57.10,59.36,57.24),# No esperes a ver cuánto te sobra para ahorrar
 ('75732',59.84,62.74,59.92),# Y el hábito número 5, el más importante. Invierte en ti
 ('75732',63.26,68.78,63.46),# Aprende algo que te permita ganar más…
 ('75732',69.24,71.24,69.26),# Porque tú eres quien genera el dinero
 ('75732',71.86,73.70,71.88),# Pero hay algo que no debes olvidar
 ('75732',74.14,77.28,74.18),# Ganar más no significa construir más patrimonio
 ('75732',77.72,81.50,77.78),# También necesitas aprender a conservar y hacer crecer lo que ganas
 ('75732',82.02,85.54,82.26),# Guárdate este video y empieza hoy con el hábito número 1
 ('75732',85.80,89.46,85.94),# Y compártelo con quien también quiera mejorar sus finanzas
]
LEAD,TAIL,MERGE_GAP=0.12,0.16,0.20
def build_segs():
    segs=[]
    for take,on,off,ws in UNITS:
        a=min(on,ws+0.25)-LEAD; b=off+TAIL
        if segs and segs[-1][0]==take and a-segs[-1][2]<MERGE_GAP: segs[-1][2]=max(b,segs[-1][2])
        else: segs.append([take,a,b])
    return [tuple(s) for s in segs]
SEGS=build_segs()
# etiquetas "HÁBITO N" por rango de tiempo del clip
LABELS=[('75732',8.96,20.10,'HÁBITO 1'),('75542',19.40,23.50,'HÁBITO 2'),('75732',24.70,33.00,'HÁBITO 2'),
        ('75732',33.00,47.90,'HÁBITO 3'),('75732',48.00,51.90,'HÁBITO 4'),('75542',51.30,56.60,'HÁBITO 4'),
        ('75732',56.90,59.65,'HÁBITO 4'),('75732',59.65,71.60,'HÁBITO 5')]
def edit_time_map():
    out=[];te=0.0
    for take,a,b in SEGS:
        out.append((te,te+(b-a),take,a)); te+=b-a
    return out,te
def src_info(te):
    m,tot=edit_time_map()
    for i,(s,e,take,a) in enumerate(m):
        if te<e or i==len(m)-1: return take,a+(te-s)
def to_edit(take,t):
    m,tot=edit_time_map()
    cand=[(s,e,a) for s,e,tk,a in m if tk==take]
    for s,e,a in cand:
        if a-0.05<=t<=a+(e-s)+0.05: return s+(t-a)
    best=min(cand,key=lambda r:min(abs(t-r[2]),abs(t-(r[2]+r[1]-r[0]))))
    s,e,a=best; return s+min(max(t-a,0),e-s)
def label_at(take,t):
    for tk,a,b,l in LABELS:
        if tk==take and a<=t<b: return l
    return None
if __name__=="__main__":
    m,tot=edit_time_map()
    for r in m: print(r[2],round(r[3],2),round(r[3]+r[1]-r[0],2),'te',round(r[0],2))
    print('total',round(tot,2),'salida',round(tot/SPEED,2))
