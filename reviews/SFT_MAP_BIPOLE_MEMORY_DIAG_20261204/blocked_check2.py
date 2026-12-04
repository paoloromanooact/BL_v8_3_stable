import sys, math; sys.argv=[""]; sys.path.insert(0, "/home/gianluca/BL_v8_3_stable/reviews/SFT_MAP_BIPOLE_MEMORY_DIAG_20261204")
import blocked_bipole_proto as B
C=B.C; ds=3*1e22/(4*math.pi*C.RSUN_CM**2)
for pos,neg,sp,sn in (((0.0,0.0),(5.0,0.0),0.5,0.5),((179.0,5.0),(-179.0,5.0),0.3,0.3),((10.0,15.0),(5.0,17.0),1.0,0.2)):
    r=C.gaussian_bipole(pos,neg,sp,sn,1e22)["effective"]; n=B.blocked_effective(pos,neg,sp,sn,1e22)
    print(pos,neg,"D_ref %.3e D_new %.3e |dD|/D_scale %.1e |dDbal|/D_scale %.1e"%(r["D_g"],n["D_g"],abs(r["D_g"]-n["D_g"])/ds,abs(r["D_bal_g"]-n["D_bal_g"])/ds))
