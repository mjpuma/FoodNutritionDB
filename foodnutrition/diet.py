"""Generic robust diet LP. Inputs must already be evidence-reviewed and harmonized."""
import numpy as np
from scipy.optimize import linprog

def solve(cost, lower, upper, requirements_min, requirements_max, food_bounds=None):
    """Matrices nutrient x food, per unit of food; None/NaN never treated as zero.
    requirements_min/max use NaN to indicate no constraint for that nutrient.
    Objective and bounds must use consistent food quantity units.
    """
    c=np.asarray(cost,dtype=float)
    lo=np.asarray(lower,dtype=float)
    hi=np.asarray(upper,dtype=float)
    mn=np.asarray(requirements_min,dtype=float)
    mx=np.asarray(requirements_max,dtype=float)
    if c.ndim!=1 or lo.ndim!=2 or lo.shape!=hi.shape or lo.shape!=(len(mn),len(c)) or mn.shape!=mx.shape:
        raise ValueError("inconsistent dimensions")
    if not np.isfinite(c).all() or (c<0).any():
        raise ValueError("invalid objective")
    if np.isinf(mn).any() or np.isinf(mx).any() or (mn[np.isfinite(mn)]<0).any() or (mx[np.isfinite(mx)]<0).any():
        raise ValueError("invalid requirement")
    active_min=np.isfinite(mn); active_max=np.isfinite(mx)
    if np.any(mn[active_min & active_max]>mx[active_min & active_max]):
        raise ValueError("inconsistent requirements")
    active=active_min | active_max
    if not np.isfinite(lo[active]).all() or not np.isfinite(hi[active]).all() or (lo[active]<0).any() or (hi[active]<lo[active]).any():
        raise ValueError("unresolved or invalid nutrient intervals in constrained rows")
    if food_bounds is None:
        food_bounds=[(0,None)]*len(c)
    if len(food_bounds)!=len(c) or any(a is None or not np.isfinite(a) or a<0 or (b is not None and (not np.isfinite(b) or b<a)) for a,b in food_bounds):
        raise ValueError("invalid food bounds")
    A=np.vstack([-lo[active_min],hi[active_max]])
    b=np.r_[-mn[active_min],mx[active_max]]
    res=linprog(c,A_ub=A if len(b) else None,b_ub=b if len(b) else None,bounds=food_bounds,method="highs")
    if not res.success:
        return {"success":False,"status":int(res.status),"message":res.message}
    return {"success":True,"quantity":res.x.tolist(),"objective":float(res.fun),
            "lower_supply":(lo@res.x).tolist(),"upper_supply":(hi@res.x).tolist()}
