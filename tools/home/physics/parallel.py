"""Find close co-runs on L1 and L4 involving a digital net. No pad or pour loading."""
from pathlib import Path
import csv,json,sys
import numpy as np
d=json.loads((Path(sys.argv[1])/'board.json').read_text())
assert d['sha']==json.loads(Path('docs/home/layout.json').read_text())['board_sha256']
dig=set('LOG_MISO LOG_MOSI LOG_SCK LOG_CS_N SWCLK SWDIO SWO SDA SCL UART_TX UART_RX BRIDGE_TX BRIDGE_RX EXT_IO NRST'.split())
ts=d['tracks']
A=np.array([t['a']for t in ts])
B=np.array([t['b']for t in ts])
W=np.array([t['width']for t in ts])
V=B-A
L=np.linalg.norm(V,axis=1)
U=V/L[:,None]
S=np.dot(U,U.T); ix,jx=np.where(np.triu(abs(S)>1-1e-8,1)); rows=[]
for i,j in zip(ix,jx):
 n,m=ts[i]["net"].split("/")[-1],ts[j]["net"].split("/")[-1]
 if n==m or (n not in dig and m not in dig) or 'GND' in (n,m) or ts[i]['layer']!=ts[j]['layer']:continue
 lo,hi=sorted((np.dot(U[i],A[j]-A[i]),np.dot(U[i],B[j]-A[i])))
 lo=max(lo,0);hi=min(hi,L[i])
 gap=abs(np.dot([U[i,1],-U[i,0]],A[j]-A[i]))-(W[i]+W[j])/2
 if gap>.8 or hi-lo<.05:continue
 fmt=lambda p: tuple(round(float(v),3) for v in p)
 rows.append((round(float(hi-lo),3),round(float(gap),4),ts[i]['layer'][0],n,m,fmt(A[i]+U[i]*lo),fmt(A[i]+U[i]*hi),float(W[i]),float(W[j])))
with Path('docs/home/physics/parallel.csv').open('w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['overlap_mm','gap_mm','side','net1','net2','start1','end1','w1_mm','w2_mm'])
    out.writerows(sorted(rows,reverse=True))
