# Reparte los tramos de 60 fotogramas que tocan los rangos pedidos entre un maximo de MACS trabajos.
import sys,json
rangos,total,macs,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),60
R=[tuple(map(int,r.split(':')))for r in rangos.split(',')]if rangos else[(0,total)]
bl=[(a,min(a+B,total))for a in range(0,total,B)if any(a<y and min(a+B,total)>x for x,y in R)]
assert bl,'ningun tramo'
n=min(macs,len(bl));j=[bl[len(bl)*i//n:len(bl)*(i+1)//n]for i in range(n)]
print('m='+json.dumps([','.join('%d:%d'%q for q in g)for g in j]))
