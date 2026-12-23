"""Find a short, smooth representative cable sweep with 4 mm insulation."""
from motion import *
from scipy.optimize import minimize
from scipy.interpolate import BPoly
def fit():
 t=np.linspace(0,1,153)
 p0=A([-19.715,35.92,-38.10]);q=cam_pt(-2.9,-5.71,-1.08)
 def evaluate(par):
  h,dx,dy,dz,hx,hy,hz,a,len1=par
  ctrl=np.array([p0,p0+[0,h,0],p0+[dx,dy,dz],q+hx*U+hy*V+hz*N,q-(np.cos(a)*U+np.sin(a)*N)*len1,q])
  b=BPoly(ctrl[:,None,:],[0.,1.])
  p=b(t);d=b(t,1);dd=b(t,2)
  rad=np.linalg.norm(d,axis=1)**3/np.maximum(1.e-10,np.linalg.norm(np.cross(d,dd),axis=1))
  u,v,n=pts(inv(CAM),p).T
  front=np.maximum(0.,BACK-n)
  side=np.hypot(np.maximum(0.,u+10.95),front)
  bottom=np.hypot(np.maximum(0.,v+11.6),front)
  right=np.hypot(np.maximum(0.,10.95-u),front)
  # lower-left hole, bounding both allowed pitch values
  ring=np.hypot(np.maximum(0.,np.hypot(u+14.25,v+14.25)-3.45),np.maximum(0.,-3.28-n))
  side_extent=np.interp(v,[-42,-30.4,-27.,-25.,-22.,-19.,-16.,34],[14.95,14.95,15.60,16.5,18.25,19.4,20.35,20.35])
  exterior=np.hypot(np.maximum(0.,-u-side_extent)*.885,front)
  clear=np.minimum(ring,np.maximum(exterior,np.min([side,bottom,right],axis=0)))
  return p,rad,ctrl,clear
 def fun(x):
  p,r,c,h=evaluate(x)
  return float(np.sum(np.linalg.norm(np.diff(p,axis=0),axis=1))*.35+.021*np.sum((x-a0)**2)+.1*np.sum(np.maximum(0.,16.5-r)**2)+np.sum(np.maximum(0.,3.35-h)**2)*30+7*np.sum(np.maximum(0.,-p[:,0]-21.)**2)+.1*np.sum(np.maximum(0.,p[:,1]-64.)**2))
 a0=np.array([15.,1.5,22.,0.,-12.,1.,-11.,.85,6.3])
 b=[(8.,19.),(-3.,7.),(13.,29.),(-8.,6.),(-17.,-4.),(-4.,5.),(-19.,-6.),(.2,1.4),(3.,9.)]
 a=minimize(fun,a0,bounds=b,method='L-BFGS-B',options={'maxiter':1200,'ftol':1e-10})
 p,r,c,clear=evaluate(a.x)
 print(a.message,'minimum R',min(r),'wire',clear.min()-2.,'length',np.linalg.norm(np.diff(p,axis=0),axis=1).sum(),c.round(7),flush=True)
 save(TMP/'routing_controls.json',dict(controls=c.round(7),bend_min=r.min(),box_clearance=clear.min()-2.))
if __name__=='__main__':fit()
