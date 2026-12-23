"""F50 integrated shoulder for B201. Board axes U,V,N. All dimensions mm."""
from design import *
SIDE=38.
PITCH=28.0   # CAD example only. Physical check before assembly.
LOW_PITCH,HIGH_PITCH=27.8,29.2
SLOT_R=1.46
# The large rear face lies on the bed. Height 0.20 + 21 x 0.16.
FACE=.74
BACK=-2.82
Y_JOIN=35.89
LAND_T=1.80
RECESS_R=3.75
STAND=9.
AF=4.50
SEAT=FACE+STAND
SHIFT=SEAT+THICK*.5
BOARD_TO_G=CAM@T(0.,0.,SHIFT)
PORT=[-10.95,10.95,-11.6,7.50,4.28]
def rim():
 from scipy.interpolate import CubicSpline
 # Even, curvature-continuous silhouette. Trim the tail against the F50 crossbar.
 side=np.array([(0,17.58),(5.7,18.17),(10.9,19.43),(14.3,20.00),(18.38,18.31),(20.0,14.18),(19.25,8.44),(18.44,.4),(19.28,-8.5),(20.,-14.28),(18.65,-19.84),(16.07,-25.21),(14.72,-30.34),(14.68,-35.5),(14.57,-38.0),(13.63,-39.48),(10.8,-39.94),(5.4,-40.0),(0,-40.0)])
 p=np.r_[side,side[-2::-1]*[-1,1]]
 d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 sp=CubicSpline(d,p,bc_type='periodic')
 return sp(np.linspace(0,d[-1],228,endpoint=False))
def screw_centres(pitch=PITCH):
 return [(su*pitch/2,sv*pitch/2) for su,sv in [(-1,1),(1,-1),(1,1),(-1,-1)]]
def geometry():
 import shapely.geometry as sg
 def rounded(x0,x1,y0,y1,r):
  return sg.box(x0+r,y0+r,x1-r,y1-r).buffer(r,quad_segs=20)
 outside=sg.Polygon(rim()).intersection(sg.box(-22,-34,22,22))
 aperture=rounded(*PORT)
 slots=[sg.LineString([(su*LOW_PITCH/2,sv*LOW_PITCH/2),(su*HIGH_PITCH/2,sv*HIGH_PITCH/2)]).buffer(SLOT_R,quad_segs=20)for su,sv in screw_centres(2.)]
 solid=outside.difference(aperture)
 for hole in slots:solid=solid.difference(hole)
 return solid,aperture,slots
