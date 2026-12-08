# Especial 30 mil seguidores en Facebook — lista de edición (fuente: selfie 64.7 s, una sola toma). Velocidad 1.0×.
FPS=30
U=[("A",2.55,5.30),("B",5.52,11.15),("C",11.40,13.80),("D",14.05,19.70),("E",19.85,27.60),("F",28.00,33.00),("G",33.35,35.85),
   ("H",36.10,40.10),("I",40.40,44.05),("J",44.55,52.25),("K",52.45,55.05),("L",55.55,60.15),("M",60.35,62.60)]
def edit_map():
    te=0;rows=[]
    for n,a,b in U: rows.append((n,a,b,te,te+(b-a))); te+=b-a
    return rows,te
ROWS,TOTAL=edit_map()
def src_at(te):
    for n,a,b,s,e in ROWS:
        if te<e or n=="M": return a+(te-s)
def to_edit(t):
    best=None
    for n,a,b,s,e in ROWS:
        if a-0.05<=t<=b+0.05: return s+(t-a)
    return min(((abs(t-a),s) for n,a,b,s,e in ROWS))[1]
