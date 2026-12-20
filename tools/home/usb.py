"""Odd- and even-mode cross-section screening of Rogi Home's short USB pair, not the connector or PHY.
Run with NumPy and SciPy. Dimensions in mm. Uses the collar's 3313 etched-wall FEM method.
"""
from pathlib import Path
import sys,csv
import numpy as np
from scipy.constants import c, epsilon_0
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'em/stack-b'))
from femcheck import axis

def pair(width, gap, rail_gap, step, extent=32, height=.0994, copper=.04064,
         inset=.00889, mask=.01524, base_mask=.03048, dk=4.1, mask_dk=3.8, *, even=False):
    """Half pair at 1 V. Odd symmetry uses a zero-potential center wall. Even symmetry uses zero normal flux."""
    left=gap/2
    right=left+width
    cuts=[left-mask,left,right,right+mask]
    offsets=[0,inset,inset,-inset,-inset]
    rail=np.inf
    if rail_gap is not None:
        rail=right+rail_gap
        cuts.extend([rail-mask,rail])
        offsets.extend([inset,inset])
    cuts.append(cuts[-1]+.075)
    offsets.append(0)
    # Mesh in rectangular coordinates, then map both etched sidewalls.
    top = height + copper
    x_ref, y_ref = np.meshgrid(
        axis(cuts, step, cuts[-1] + extent * height),
        axis([height, height + base_mask, top, top + mask], step, top + extent * height),
    )
    taper = np.clip((y_ref - height) / copper, 0, 1)
    x = (x_ref + taper * np.interp(x_ref, [0] + cuts, offsets)).ravel()
    y = y_ref.ravel()
    nodes = np.arange(x.size).reshape(x_ref.shape)
    a, b, d, e = [v.ravel() for v in (
        nodes[:-1, :-1], nodes[:-1, 1:], nodes[1:, :-1], nodes[1:, 1:])]
    cells = np.vstack((np.column_stack((a, b, e)), np.column_stack((a, e, d))))
    metal = (y_ref >= height) & (y_ref <= top)
    signal = ((x_ref >= left) & (x_ref <= right) & metal).ravel()
    ground = (((x_ref >= rail) & metal) | (y_ref == 0) | (x_ref == 0)).ravel()
    if even:
        ground = (((x_ref >= rail) & metal) | (y_ref == 0)).ravel()
    xc = x_ref.ravel()[cells].mean(axis=1)
    yc = y[cells].mean(axis=1)
    coating = ((yc < height + base_mask) |
               ((yc < top + mask) & (((xc > left - mask) & (xc < right + mask)) | (xc > rail - mask))))
    er = np.where(yc < height, dk, np.where(coating, mask_dk, 1.0))

    # Linear triangular shape functions. Length units cancel in the 2D energy.
    xt, yt = x[cells], y[cells]
    px = np.roll(yt, -1, axis=1) - np.roll(yt, 1, axis=1)
    py = np.roll(xt, 1, axis=1) - np.roll(xt, -1, axis=1)
    twice_area = (xt * px).sum(axis=1)
    assert (twice_area > 0).all()
    local = ((px[:, :, None] * px[:, None, :] + py[:, :, None] * py[:, None, :])
             / (2 * twice_area[:, None, None]))
    rows = np.broadcast_to(cells[:, :, None], local.shape).ravel()
    cols = np.broadcast_to(cells[:, None, :], local.shape).ravel()
    free = ~(signal | ground)

    def capacitance(relative_permittivity):
        coeffs = (local * relative_permittivity[:, None, None]).ravel()
        matrix = coo_matrix((coeffs, (rows, cols)), shape=(len(x), len(x))).tocsr()
        potential = signal.astype(float)
        potential[free] = spsolve(matrix[free, :][:, free], -(matrix @ potential)[free])
        residual = matrix @ potential
        assert np.max(np.abs(residual[free])) < 1e-8
        # Charge per unit length on one entire trace in the selected mode.
        return epsilon_0 * (potential @ residual)

    loaded = capacitance(er)
    vacuum = capacitance(np.ones(len(cells)))
    assert 0 < vacuum <= loaded
    # Keep the original pair convention for odd mode. Even mode likewise
    # returns twice the per-line modal impedance, not common-mode impedance.
    return 2 / (c * np.sqrt(loaded * vacuum)), loaded / vacuum

if __name__=='__main__':
    with (ROOT/'docs/home/usb.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['trace_mm','pair_edge_gap_mm','ground_side_gap_mm','mesh_um','extent_heights','Zdiff_ohm','effective_Dk'])
        for gap in [.28,.34,1.11,1.74,1.88]:
            for side in [.16,.25,None]:
                for step,extent in [(.006,32),(.003,32),(.003,64)]:
                    z,er=pair(.16,gap,side,step,extent)
                    out.writerow([.16,gap,side or 'open',step*1000,extent,round(z,3),round(er,4)])
                print(gap,side,round(z,2),flush=True)
