"""Python port of parts of itm_variant/multi_edge_diffraction_rev1.m (nu_point, principal,
horizon_points, isolated_secondary, the p526_cascaded_isolated case), written by the B40
red-team reviewer (2026-12-01) and copied here unchanged for B40. Used only to check that
the per-row edge geometry reproduces the archived Lba_C2; it is not a model."""
import math
def J(nu): return 6.9+20*math.log10(math.sqrt((nu-0.1)**2+1)+nu-0.1) if nu>-0.78 else 0.0
def nu_point(k,a,b,x,z,lam,ae):
    dan=x[k]-x[a]; dnb=x[b]-x[k]; dab=x[b]-x[a]
    h=z[k]+dan*dnb/(2*ae)-(z[a]*dnb+z[b]*dan)/dab
    return h*math.sqrt(2*dab/(lam*dan*dnb))
def principal(a,b,x,z,lam,ae):
    if b-a<2: return -math.inf,a
    best=(-math.inf,a)
    for i in range(a+1,b):
        v=nu_point(i,a,b,x,z,lam,ae)
        if v>best[0]: best=(v,i)
    return best
def horizon(x,z,ae):
    n=len(x)-1; d=x[n]
    tt=[((z[i]-z[0])/x[i]-x[i]/(2*ae),i) for i in range(1,n)]
    tr=[((z[i]-z[n])/(d-x[i])-(d-x[i])/(2*ae),i) for i in range(1,n)]
    tht,jt=max(tt, key=lambda t:(t[0],-t[1])); thr,jr=max(tr, key=lambda t:(t[0],-t[1]))
    dt=(z[n]-z[0])/d-d/(2*ae); dr=(z[0]-z[n])/d-d/(2*ae)
    blocked=False; i1=n; i2=0
    if tht>dt: i1=jt; blocked=True
    if thr>dr: i2=jr; blocked=True
    if blocked and (i1==n or i2==0):
        if i1==n: i1=i2
        else: i2=i1
    return i1,i2,blocked
def isolated_secondary(a,b,p,x,z,lam,ae):
    L=0; kb=p; nub=-math.inf; wb=0
    if b-a<3: return L,kb,nub,wb
    n=len(x)-1
    ks=list(range(a+1,b))
    nu=[nu_point(k,a,b,x,z,lam,ae) for k in ks]
    H=[z[k]+x[k]*(x[n]-x[k])/(2*ae)-(z[0]*(x[n]-x[k])+z[n]*x[k])/x[n] for k in ks]
    xk=[x[k] for k in ks]
    if p==b: H=H[::-1]; nu=nu[::-1]; xk=xk[::-1]; ks=ks[::-1]
    m=len(H); runmin=[]; atmin=[]; cur=math.inf; ci=0
    for j in range(m):
        if H[j]<=cur: cur=H[j]; ci=j
        runmin.append(cur); atmin.append(ci)
    best=0
    for j in range(m):
        if j==0: c=0; iv=0
        else: c=H[j]-runmin[j-1]; iv=atmin[j-1]
        d1=abs(xk[j]-xk[iv]); d2=abs(xk[iv]-x[p])
        r1=math.sqrt(lam*d1*d2/max(d1+d2,1e-300))
        w=min(1,c/(0.6*r1)) if (c>0 and r1>0) else 0
        v=w*J(nu[j])
        if v>best: best=v; L=v; kb=ks[j]; nub=nu[j]; wb=w
    return L,kb,nub,wb
def run(method,x,z,f,ae=1e15):
    lam=299.792458/f; n=len(x)-1
    if method=='epstein_peterson':
        i1,i2,bl=horizon(x,z,ae)
        if (not bl) or i1>i2:
            nu,p=principal(0,n,x,z,lam,ae); return J(nu),[p+1]
        if i1==i2: return J(nu_point(i1,0,n,x,z,lam,ae)),[i1+1]
        return J(nu_point(i1,0,i2,x,z,lam,ae))+J(nu_point(i2,i1,n,x,z,lam,ae)),[i1+1,i2+1]
    if method=='deygout':
        nup,p=principal(0,n,x,z,lam,ae)
        if nup>-0.78:
            nut,t=principal(0,p,x,z,lam,ae); nur,r=principal(p,n,x,z,lam,ae)
            return J(nup)+J(nut)+J(nur),[t+1,p+1,r+1]
        return 0,[p+1]
    if method=='p526_cascaded_isolated':
        nup,p=principal(0,n,x,z,lam,ae)
        if nup>-0.78:
            Jp=J(nup); Lt,t,nut,wt=isolated_secondary(0,p,p,x,z,lam,ae); Lr,r,nur,wr=isolated_secondary(p,n,p,x,z,lam,ae)
            C=10+0.04*x[n]/1000; T=1-math.exp(-Jp/6)
            return Jp+T*(Lt+Lr+C),dict(edges=[t+1,p+1,r+1],w=[wt,1,wr],Jp=Jp,TC=T*C,sec=T*(Lt+Lr))
        return 0,dict(edges=[p+1])
