"""From ../ac/section.py, allowing separate JLC substrate/trace mask. Quasi-static 2D capacitance of the nominal cross-section, dimensions in mm."""
import numpy as np
from scipy.constants import c, epsilon_0
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from functools import lru_cache


def mesh(points, step, extent):
    """Conform to every dielectric and metal boundary. Grade the exterior mesh."""
    points = sorted(set(points))
    axis = [points[0]]
    for a, b in zip(points, points[1:]):
        axis.extend(np.linspace(a,b, max(1,int(np.ceil((b-a)/step)))+1)[1:])
    while axis[-1] < extent:
        axis.append(axis[-1] + step)
        step *= 1.12
    return np.array(axis)


@lru_cache(None)
def section(width, height, er, copper, mask, mask_er, gap=None, step=.006, extent=20, field=False, substrate_mask=None):
    """Solve a symmetric line with optional infinite side rails tied to ground."""
    w = width/2
    h, t, m = height, copper, mask
    m0 = m if substrate_mask is None else substrate_mask
    rail = np.inf if gap is None else w + gap
    xp = [0,w,w+m] + ([] if gap is None else [rail-m,rail])
    x = mesh(xp, step, max(xp)+extent*h)
    y = mesh([0,h,h+m0,h+t,h+t+m], step, h+t+m+extent*h)
    X, Y = np.meshgrid(x,y)
    trace = (X<=w) & (Y>=h) & (Y<=h+t)
    gnd = (Y==0) | ((X>=rail) & (Y>=h) & (Y<=h+t))
    Xc, Yc = np.meshgrid((x[1:]+x[:-1])/2,(y[1:]+y[:-1])/2)
    coated = (Yc<h+m0) | ((Yc<h+t+m) & ((Xc<w+m) | (Xc>rail-m)))
    eps = np.where(Yc<h, er, np.where(coated, mask_er, 1.))
    known = (trace | gnd).ravel()
    idx = np.arange(X.size).reshape(X.shape)
    a = np.r_[idx[:,:-1].ravel(),idx[:-1,:].ravel()]
    b = np.r_[idx[:,1:].ravel(),idx[1:,:].ravel()]
    def capacitance(d):
        # Conservative flux using one half of each adjacent material cell.
        ex = np.pad(d*np.diff(y)[:,None],((1,1),(0,0)))
        ey = np.pad(d*np.diff(x)[None,:],((0,0),(1,1)))
        gx = (ex[1:]+ex[:-1]) / (2*np.diff(x)[None,:])
        gy = (ey[:,1:]+ey[:,:-1]) / (2*np.diff(y)[:,None])
        g = np.r_[gx.ravel(), gy.ravel()]
        mat = coo_matrix((np.r_[g,g,-g,-g], (np.r_[a,b,a,b],np.r_[a,b,b,a])),
                         shape=(X.size,X.size)).tocsr()
        v = trace.astype(float).ravel()
        v[~known] = spsolve(mat[~known][:,~known], -(mat@v)[~known])
        assert v.min() >= -1e-8 and v.max() <= 1+1e-8
        if field:
            return x,y,v.reshape(X.shape)
        return 2*epsilon_0*np.sum(g*(v[a]-v[b])**2)
    if field:
        return capacitance(eps)
    ca, cd = capacitance(np.ones_like(eps)), capacitance(eps)
    return float(1/(c*np.sqrt(ca*cd))), float(cd/ca)
