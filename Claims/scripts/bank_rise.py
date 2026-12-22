"""S10. Use display bank and projected leveling separately. Frame 1 is WMV picture zero."""
import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import savgol_filter
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from redline import center, ring, poses, save
from panorama_rise import load

FIRST, LAST = 868, 925
A, B = FIRST-1, LAST-1
RADIUS = float(np.linalg.norm(ring-center))
assert RADIUS == 59 and ring[0] == center[0]

def rotation(xy,angle):
    # CCW rotation on the displayed picture, y increasing down.
    x,y=xy.T
    c,s=np.cos(angle),np.sin(angle)
    return np.column_stack((c*x+s*y,c*y-s*x))

def register(bank):
    # For fixed angles, solve only the translations of the 207 cloud anchors.
    # Match the isotropic soft L1 loss of Studies/Katana, 1.5 pixel scale.
    matches=np.loadtxt("data/matches.csv",delimiter=",",skiprows=1)
    assert len(matches)==8179
    i,j=matches[:,:2].astype(int).T
    assert not np.any(i%5) and not np.any(j%5)
    u=rotation(matches[:,2:4]-center,bank[i])
    v=rotation(matches[:,4:6]-center,bank[j])
    m=len(i)
    M=coo_matrix((np.r_[np.ones(m),-np.ones(m)],
                 (np.tile(np.arange(m),2),np.r_[j//5,i//5])),shape=(m,207)).tocsr()[:,1:]
    w=np.ones(m)
    target=u-v
    for _ in range(80):
        rhs=M.T.multiply(w).tocsr()
        xy=spsolve(rhs@M,rhs@target)
        err=M@xy-target
        next_w=1/np.sqrt(1+np.sum(err**2,axis=1)/1.5**2)
        if np.max(np.abs(next_w-w))<1e-9: break
        w=next_w
    else: raise ValueError("Cloud registration did not converge")
    anchors=np.vstack([[0,0],xy])
    return np.column_stack([np.interp(np.arange(1031),np.arange(0,1031,5),v)
                            for v in anchors.T])

def measure():
    hud=load("display")
    assert np.array_equal(hud["frame"],np.arange(1031))
    raw=-(hud["left_arm_deg"]+hud["right_arm_deg"])/2
    bank=savgol_filter(median_filter(raw,size=5),31,2)
    np.testing.assert_allclose(bank,-hud["bank_deg"],atol=1e-9)
    source=load("straight-centroids")
    patch=np.column_stack((source["x"],source["y"]))-center
    projected=poses("projected")
    actual=load("red-native")
    actual=actual[actual["method"]=="projected"]
    arms=np.column_stack([actual["arms_native_x"],actual["arms_native_y"]])-center
    records=[]
    for law,degrees in [("bank",bank),("projected",-projected[:,2])]:
        a=np.deg2rad(degrees)
        centers=register(a)
        if law=="projected":
            np.testing.assert_allclose(centers,projected[:,:2],atol=.001,rtol=0)
        up=centers[A,1]-centers[:,1]
        rise=RADIUS*(np.cos(a)-np.cos(a[A]))
        phi=np.deg2rad(raw)
        raw_rise=RADIUS*(np.cos(phi)-np.cos(phi[A]))
        # Hold the black centroid at its starting detector offset for the geometric control.
        initial=rotation(np.broadcast_to(patch[A],patch.shape),a)[:,1]
        moved=rotation(patch,a)[:,1]
        patch_rotation=initial[A]-initial
        motion=initial-moved
        patch_up=up+patch_rotation+motion
        # Alternative convention: subtract the change in orientation at the end location.
        held=rotation(patch,np.full_like(a,a[A]))[:,1]
        patch_start_axes=up+held[A]-held
        arm_off=rotation(arms,a[705:1016])[:,1]
        for k in range(830,1016):
            row=dict(method=law,frame=k+1,video_seconds=k*1001/30000,
                bank_raw_deg=raw[k],bank_deg=bank[k],level_ccw_deg=degrees[k],
                ring_x=-RADIUS*np.sin(a[k]),ring_height=RADIUS*np.cos(a[k]),
                raw_bank_ring_only=raw_rise[k],ring_rotation=rise[k],
                ring_observed=rise[k]+up[k],ring_residual=up[k],
                patch_rotation=patch_rotation[k],patch_observed=patch_up[k],
                patch_residual=up[k]+motion[k],patch_residual_initial_axes=patch_start_axes[k],
                patch_motion=motion[k],arm_observed=up[k]+arm_off[A-705]-arm_off[k-705],
                center_left=centers[A,0]-centers[k,0])
            if k==B:
                print(law,{key:round(float(val),5) for key,val in row.items() if key!="method"})
            if law=="projected" and k<=B:
                for key,obs in [("ring_observed","ring_up"),("ring_residual","center_up"),
                                ("patch_observed","patch_up"),("arm_observed","arms_up")]:
                    assert abs(row[key]-(actual[obs][k-705]-actual[obs][A-705]))<.0003
            records.append(row)
    save("bank-rise",records)
    return records
if __name__=="__main__":
    measure()
