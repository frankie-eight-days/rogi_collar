"""Fast regression for the C++ stream extension. No PCB or temporary board."""
import os
import subprocess
import unittest

import numpy as np


def impulse(drive, extended=True, open_metal=False):
    # Nonuniform spacing, three identically terminated z ports and a PEC via.
    nx,ny,nz,nt = 15,17,19,180
    shape = (nz,ny,nx)
    h = [np.linspace(.8,1.3,n,dtype='<f4') for n in (nx,ny,nz)]
    dt,z0 = .32,376.730313
    loc = [(8,7,5),(8,9,10),(8,8,7)]
    via = (8,7,7)
    index = lambda p:int(np.ravel_multi_index(p,shape))
    p,q,r = np.roll([index(a) for a in loc],-drive)
    A = np.ones((3,*shape),dtype='<f4')
    B = dt*A
    if not open_metal:
        A[(2,*via)] = B[(2,*via)] = 0.
    for j,(k,y,x) in enumerate(loc):
        area = h[0][x-1:x+1].mean()*h[1][y-1:y+1].mean()
        beta = dt*z0*h[2][k]/(100*area)
        A[2,k,y,x] = (1-beta)/(1+beta)
        B[2,k,y,x] = dt/(1+beta)
        if j==drive:
            src = B[2,k,y,x]*z0/(50*area)
    def binary(a,t='<f4'):
        return np.asarray(a,dtype=t).tobytes()
    stream = binary([nx,ny,nz,nt,-p if extended else p,q],'<i4')+binary([dt,src])
    stream += b''.join(binary(h[d])+binary(A[d])+binary(B[d]) for d in range(3))
    stream += binary(np.arange(nt)==1)+binary([0,0,0],'<i4')+binary(np.zeros(2*nt),'<f8')
    if extended:
        stream += binary([index(via) if open_metal else r,1,index(via)],'<i4')
    result = subprocess.run([os.environ['ROGI_YEE']],input=stream,stdout=subprocess.PIPE,check=True)
    out = np.frombuffer(result.stdout,'<f4')
    n = 3 if extended else 2
    return out[:n*nt].reshape(nt,n),out[n*nt:]


class TestSolver(unittest.TestCase):
    def test_legacy(self):
        short,_ = impulse(0,False)
        extra,i = impulse(0,True)
        np.testing.assert_array_equal(short,extra[:,:2])
        self.assertGreater(abs(i).max(),1e-5)

    def test_reciprocity(self):
        a = np.stack([np.roll(impulse(d)[0],d,axis=1) for d in range(3)],axis=-1)
        np.testing.assert_allclose(a,a.swapaxes(1,2),rtol=1e-4,atol=1e-7)

    def test_probe(self):
        # Replace the via by air. Its circulation is displacement current.
        # At this unsourced air edge the integrated H equals area * dE / dt.
        a,probe = impulse(0,True,True)
        self.assertTrue(np.isfinite(a).all() and np.isfinite(probe).all())
        self.assertGreater(np.linalg.norm(probe-impulse(0)[1]),1e-4)
        area = np.prod([np.linspace(.8,1.3,n)[6:8].mean() for n in (15,17)])
        delta = probe.astype(float)*.32/area
        np.testing.assert_allclose(a[:,2],np.cumsum(delta)-.5*delta,rtol=1e-4,atol=1e-7)


if __name__=='__main__':
    unittest.main()
