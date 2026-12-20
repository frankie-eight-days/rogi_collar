"""Discrete sweep of candidate component values, before the stock filter. Use a common RF reference for all trials."""
from itertools import product
import csv
import json
import numpy as np
from network import HERE, OLD, value, network, mismatch, gain

JLC = dict(height=.0994,er=4.1,trace_mask=.01524,substrate_mask=.03048,mask_er=3.8)
CASES = {
 'centres':dict(),
 'edges':dict(mode='edges'),
 'side':dict(gap=.2),
 'side_edges':dict(gap=.2,mode='edges'),
 'loaded':dict(mode='edges',parasitic=True,pad_pf=.055,return_nh=.25),
 'stress':dict(parasitic=True,pad_pf=.08,return_nh=.40)}
F_TUNE = np.r_[902.,915.,928.,1804.,1830.,1856.,2706.,2745.,2784.]
CHOICES = {'TX':{'L401':[2.7,3.,3.3,3.6,3.9], 'C401':[4.7,5.1,5.6,6.2,6.8],
                 'L403':[7.5,8.2,9.1,10.], 'C403':[3.3,3.9,4.3,4.7,5.1],
                 'C405':[2.7,3.,3.3,3.6,3.9], 'C402':[1.8,2.,2.2,2.4,2.5,2.7]},
           'RX':{'L405':[9.1,10.,11.,12.,13.], 'C411':[3.3,3.9,4.3,4.7,5.1,5.6,6.2,6.8],
                 'C412':[2.2,2.4,2.5,2.7,3.,3.3,3.6,3.9,4.3,4.7]}}


def values(data,names):
    return np.round([value(data['parts'][r])*(1.e9 if r[0]=='L' else 1.e12) for r in names],6)


def evaluate(port,data,sets,names,models=CASES):
    freqs = F_TUNE if port=='TX' else F_TUNE[:3]
    worst,mean,h2,h3 = [],[],[],[]
    for case,kw in models.items():
        fun=network(data,port,freqs,names,**JLC,**kw)
        zs,vs=[],[]
        for chunk in np.array_split(sets,1+len(sets)//1024):
            z,v=fun(chunk)
            zs.append(z)
            vs.append(v)
        z,v=np.vstack(zs),np.vstack(vs)
        g=mismatch(port,z[:,:3])
        worst.append(g.max(axis=1))
        mean.append(np.sqrt((g*g).mean(axis=1)))
        if port=='TX':
            gt=gain(z,v)
            h2.append(gt[:,3:6].max(axis=1))
            h3.append(gt[:,6:].max(axis=1))
    return [np.array(a).T for a in [worst,mean,h2,h3]]


def scores(port,data,choices):
    names=list(choices)
    sets=np.array(list(product(*choices.values())))
    baseline=values(OLD,names)
    assert np.any((sets==baseline).all(axis=1))
    worst,mean,h2,h3=evaluate(port,data,sets,names)
    cnt=(sets!=baseline).sum(axis=1)
    score=.45*worst[:,:4].max(axis=1)+.3*mean[:,:5].mean(axis=1)+.15*worst[:,4]+.1*worst[:,5]+.004*cnt
    if port=='TX':
        # Discount excessive incremental loss of harmonic rejection in the surrogate.
        penalty = np.maximum(0,h2.max(axis=1)+32)+np.maximum(0,h3.max(axis=1)+30)
        score += .008*penalty
    max_edits=3 if port=='TX' else 2
    eligible=(cnt<=max_edits)
    if port=='TX':
        eligible &= (sets[:,names.index('C402')]==2.5)
    rank=np.argsort(np.where(eligible,score,np.inf))
    def fmt(i):
        v=' '.join(f'{r}={x:g}' for r,x in zip(names,sets[i]))
        factors=[float(worst[i,k]) for k in range(len(CASES))]
        return [port,v,int(cnt[i]),*factors,h2[i].max() if port=='TX' else '',
                h3[i].max() if port=='TX' else '',float(score[i])]
    selected=values(data,names)
    idx=np.flatnonzero((sets==selected).all(axis=1))[0]
    print(port,'trials',len(sets),'shortlist',eligible.sum(),'selected rank',list(rank).index(idx)+1)
    return [fmt(i) for i in rank[:10]]


if __name__=='__main__':
    data=json.loads((HERE/'layout.json').read_text())
    with (HERE/'ranking.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['port','parts_pF_nH','changes',*CASES,'H2_dB','H3_dB','score'])
        for port in ['TX','RX']:
            writer.writerows(scores(port,data,CHOICES[port]))
