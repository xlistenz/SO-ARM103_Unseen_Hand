"""Nominal dimensions in mm for a 38 x 38 PCB, retained outer breakaway frame."""
from base import *
BOARD=38.; THICK=1.50
LENS_OD=16.;LENS_FORWARD=25. # from the user, front PCB face -> outermost front ring
TIP_N=LENS_FORWARD+THICK/2
YT,ZT,ANGLE=63.,-19.30,37.
cc,ss=np.cos(np.deg2rad(ANGLE)),np.sin(np.deg2rad(ANGLE))
CAM=T(0,YT,ZT)@R('x',ANGLE) # local U across, V to top of board, N forward
O=CAM[:3,3]; U=CAM[:3,0];V=CAM[:3,1];N=CAM[:3,2]
def cam_pt(u,v,n):return pts(CAM,[u,v,n])
def loc(y,z):return (cc*(y-YT)+ss*(z-ZT),-ss*(y-YT)+cc*(z-ZT))
def unit_moduli(factor=1.):
 # transversely isotropic approximation. U,V on bed, +N builds in print.
 # Voigt = xx, yy, zz, xy, yz, zx, engineering shear.
 ex,ez,nu,gz=1300.,920.,.32,325.
 s=np.diag([1/ex,1/ex,1/ez,2*(1+nu)/ex,1/gz,1/gz])
 for i,jj in [(0,1),(0,2),(1,2)]:s[i,jj]=s[jj,i]=-nu/ex
 return np.linalg.inv(s)*factor
