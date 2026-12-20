"""Sub-grid trace continuity fixes and controlled changes to simulation arrays only."""
import numpy as np
from scipy.ndimage import label


def perturb(case, log, grid, maps, er):
    x, y, z = grid
    top, plane = maps[:2]
    # The original connected-pixel lookup is finer than the Yee grid. Sampling
    # loses the diagonal C502 branch and sometimes the narrow split-pad bridge.
    # Stamp only the missing Manhattan links on the exported centerlines.
    original = top.copy()
    for a, b in [(-3.99, -9.74), (-3.45, -9.20), (-3.45, -8.72),
                 (-.825, -13.33), (-.825, -12.27)]:
        if a in (-3.99, -.825) and b != -12.27:
            ix, iy = abs(x-a).argmin(), abs(y-b).argmin()
            continue
        u, v = abs(x-a).argmin(), abs(y-b).argmin()
        while (ix, iy) != (u, v):
            if ix != u and (iy == v or abs(x[ix]-a) >= abs(y[iy]-b)):
                ix += int(np.sign(u-ix))
            else:
                iy += int(np.sign(v-iy))
            assert top[iy,ix] in (0, 3)
            top[iy,ix] = 3
    log['restored_xy'] = [[x[i], y[j]] for j,i in np.argwhere(top != original)]
    assert all(label(top == i)[1] == 1 for i in (2, 3))
    if case in ('infill', 'cut'):
        # Positive controls: invade the GNSS window OR break the LoRa reference,
        # never touch the source itself. Physical clearances are not recommendations.
        if case == 'infill':
            mask = (abs(x[None,:]) <= 2.50) & (y[:,None] <= -8.25) & (y[:,None] >= -13.70)
            val = 1
        else:
            mask = (abs(x[None,:]-1.75) < .90) & (y[:,None] >= 11.30) & (y[:,None] <= 13.65)
            val = 0
        log['changed_plane_nodes'] = int(np.count_nonzero(plane[mask] != val))
        assert log['changed_plane_nodes'] > 0
        plane[mask] = val
    if case in ('case', 'worn'):
        # Nominal FreeCAD seat 4.70 + board .80 = 5.50 above the base.
        # Use exact axial fill fractions for the two 0.50 mm skins. In XY use
        # area sampling to avoid disappearing sidewalls at the air-grid boundary.
        dz = np.diff(z)[:,None,None]
        def fraction(a,b):
            return np.clip((np.minimum(z[1:],b)-np.maximum(z[:-1],a))[:,None,None]/dz,0,1)
        outer = inner = strap = 0.
        for fx in (.125,.375,.625,.875):
            for fy in (.125,.375,.625,.875):
                xx = (x[:-1]+fx*np.diff(x))[None,:]
                yy = (y[:-1]+fy*np.diff(y))[:,None]
                rr = xx**2+yy**2
                outer = outer + (rr <= 15.85**2)/16
                inner = inner + ((rr <= 14.8**2) & (yy >= -14.50))/16
                strap = strap + ((abs(xx-1.75) <= 5) & (yy > 15.85) & (yy < 112))/16
        shell = fraction(-5.5,2.4)*outer - fraction(-5,1.9)*inner
        # 10 x 1.5 mm homogeneous dielectric strip encloses the wire.
        sleeve = fraction(-.15,1.35)*strap
        er[:-1,:-1,:-1] += 1.7*shell + 1.3*sleeve
        log['shell_volume_mm3'] = float(np.einsum('kji,k,j,i',shell,np.diff(z),np.diff(y),np.diff(x)))
