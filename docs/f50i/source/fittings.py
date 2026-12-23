"""Simplified fastener geometry for a free-standing CAD reference. All axes local U,V,N.
The clearance cylinders stand in for thread engagement. They are not tap diameters.
No patterned PCB traces or vendor CAD are used as mechanical dimensions.
"""
from solid import *
from carrier_specs import *
def post():
 q=cq.Workplane("XY",origin=(0,0,FACE)).polygon(6,AF/math.cos(math.pi/6)).extrude(STAND).val()
 q=planar(q,2,FACE,SEAT,.13,'column edges')
 bore=cq.Solid.makeCylinder(1.26,11.,(0,0,0))
 return holes(q,bore)
def bolt():
 # panel head thickness and slot only illustrative. External clash envelope uses 2 mm.
 a=cq.Solid.makeCylinder(2.50,1.20,(0,0,0))
 a=blend(a,.46,lambda e:abs(e.Center().z-1.2)<.001,'cap')
 a=add(a,cq.Solid.makeCylinder(1.215,5.1,(0,0,-5.)))
 a=blend(a,.10,lambda e:abs(e.Center().z+5.)<.001,'tip')
 b=block(-1.28,1.28,-.265,.265,.62,1.50)
 return holes(a,b,move(b,R('z',90)))
def fitting_set():
 stud=post();s=bolt();parts={}
 for n,(x,y) in enumerate(screw_centres()[:2]):
  parts['post'+str(n+1)]=(move(stud,CAM@T(x,y,0.)@R('z',12.+n*8.)),'brass','posts')
  parts['top'+str(n+1)]=(move(s,CAM@T(x,y,SEAT+THICK)@R('z',24.+n*17.)),'steel','tops')
  parts['back'+str(n+1)]=(move(s,CAM@T(x,y,FACE-LAND_T)@R('x',180.)@R('z',14.+n*19.)),'steel','backs')
 return parts
def board_parts():
 board=block(-19,19,-19,19,SEAT,SEAT+THICK)
 through=[]
 for x,y in screw_centres():
  through.append(cq.Solid.makeCylinder(1.35,4,(x,y,SEAT-1)))
  through.append(cq.Solid.makeCylinder(1.02,4,(np.sign(x)*17,np.sign(y)*17,SEAT-1)))
 board=holes(board,*through)
 zf=SEAT+THICK
 boxfront=block(-10,10,-10,10,zf,SHIFT+9.6)
 lens=cq.Solid.makeCylinder(LENS_OD/2.,TIP_N-9.6-.18,(0.,0.,SHIFT+9.6))
 glass=cq.Solid.makeCylinder(LENS_OD/2.,.18,(0.,0.,SHIFT+TIP_N-.18))
 back=block(-10.,10.,-.6,10.,SEAT-3.3,SEAT)
 port=block(-2.9,8.6,-9.91,-1.51,-3.33,SEAT)
 parts={'B201 board 38x38x1.50 P28 EXAMPLE':(board,'202A34'),'M12 base envelope':(boxfront,'252629'),'Lens D16':(lens,'171F27'),'Front 25 beyond PCB':(glass,'25475C'),'Illustrative IC block':(back,'353C42'),'Example plug location':(port,'343B40')}
 return {k:(move(v,CAM),c)for k,(v,c)in parts.items()}
