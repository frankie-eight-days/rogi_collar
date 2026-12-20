"""Make a two-panel plot of sensitivity, with one fixed network per curve family."""
from audit import D, BAND, match, power, load
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

f,z,_,_=load('main')
ix=[list(f).index(h) for h in BAND]
mid=list(f).index(915)
ink='#152f37';teal='#00796e';amber='#a96213';red='#b94426';gray='#546b74'
paper='#fafbf8'
plt.rcParams.update({'font.size':12,'axes.labelcolor':ink,'text.color':ink,
'axes.edgecolor':'#cbd7d7','xtick.color':gray,'ytick.color':gray,'font.family':'DejaVu Sans'})
fig=plt.figure(figsize=(14,7.6),dpi=140,facecolor=paper)
fig.text(.05,.935,'ROGI COLLAR    /    ANTENNA STUDY     01',color=teal,weight='bold',fontsize=12)
fig.text(.95,.935,'3D FDTD    /    50 Ω PORTS',ha='right',color=gray,fontsize=11)
fig.text(.05,.848,'Moving the feed changes the match',fontsize=27,weight='bold')
fig.text(.05,.793,'Modeled fraction of available power reaching the 915 MHz antenna port. Only part of that power can radiate.',fontsize=13,color=gray)
def chart(left,title,subtitle,top):
    ax=fig.add_axes([left,.225,.388,.38],facecolor=paper)
    fig.text(left-.024,.702,title,fontsize=15,weight='bold')
    fig.text(left-.024,.665,subtitle,fontsize=11,color=gray)
    ax.set_xlim(900,930);ax.set_ylim(0,top)
    ax.set_xticks(BAND);ax.set_xlabel('Frequency (MHz)',labelpad=8)
    ax.set_yticks([0,10,20,30,40,50] if top<70 else [0,25,50,75,100])
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.grid(which='major',axis='y',color='#dbe3e0')
    ax.axvline(915,color='#cbd7d7',lw=1,ls='--')
    ax.spines[['top','right','left']].set_visible(False)
    ax.tick_params(length=0,pad=7)
    return ax
a=chart(.085,'01   Fixed, lossless matching network','Tuned at 915 MHz for the original board only.',104)
b=chart(.562,'02   Inductor loss included','Retuned once on the original board with assumed Q = 40.',52)
for ax,q in [(a,np.inf),(b,40.)]:
    net=match(z[mid],q)
    for n,c,m in [('load',amber,'s'),('main',teal,'o'),('revised',red,'D')]:
        zi=load(n)[1]
        val=power(f[ix],zi[ix],net,q)*100
        ax.plot(f[ix],val,color=c,marker=m,ms=6,lw=2.2,markeredgecolor=paper,markeredgewidth=.7,zorder=4)
    ax.plot(f[ix],100*power(f[ix],z[ix]),color=gray,marker='.',ls=':',lw=1.5)
for xpos,label,color,mark in [(.06,'Original feed',teal,'●'),(.251,'With lossy body surrogate',amber,'■'),
                               (.531,'Feed moved 1.70 mm',red,'◆'),(.776,'Original, unmatched',gray,'···')]:
    fig.text(xpos,.086,mark,fontsize=16,va='center',color=color,fontweight='bold')
    fig.text(xpos+.026,.086,label,fontsize=11,va='center',color=ink)
fig.text(.05,.029,'Five sampled frequencies per curve. Thin conductor model. This comparison cannot establish gain, GPS reception or range.',fontsize=11,color=gray)
fig.savefig(D/'sensitivity.png',facecolor=paper)
