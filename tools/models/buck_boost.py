"""Local fit models. Use FreeCAD's pythonocc bindings, same environment as semiconductors.py."""
from pathlib import Path
from semiconductors import DIM, Model, box, write_step, CORE, METAL, ROOT

def converter():
    # TI DSK0010A outline 4218903/C. The footprint has longer solder lands.
    DIM['TPS63900_DSK'] = (2.5, 2.5, .80)
    m = Model('TPS63900_DSK')
    for i in range(5):
        for n,x in [(1+i,-1.05), (10-i,1.05)]:
            m.pad(str(n), box(x,1-i*.5,0,.4,.25,.20,.012))
    m.pad('11',box(0,0,0,1.2,2,.20,.012))
    m.body(.025,.021,True)
    m.index(-.86,.86,.096)
    m.legend('639',.46)
    return m

def inductor():
    # DFE201612E maximum seated height. Terminal wrap is illustrative.
    DIM['Power_2016']=(2,1.6,1.20)
    m=Model('Power_2016')
    for n,x in [('1',-.805),('2',.805)]:
        m.pad(n,box(x,0,0,.39,1.57,.22,.027),METAL)
    m.add('Shielded molded core',CORE,box(0,0,.22,2,1.6,.98,.075))
    m.add('Lower core',CORE,box(0,0,.048,1.22,1.54,.172,.019))
    return m

if __name__=='__main__':
    for m in (converter(),inductor()):
        write_step(ROOT/'hardware/collar/Rogi.3dshapes'/(m.name+'.step'),m)
