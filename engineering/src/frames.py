"""SO101 mm coordinate system from the pinned URDF, with explicit near-orthogonal angle cleanup.
Conventions: J1 axis above the table at (0,0), +X faces forwards. All public joint angles in degrees.
G = RB9 main-frame coordinates; Z points towards tip. No serial/motor I/O."""
import math,os,json
from pathlib import Path
import numpy as np
from xml.etree import ElementTree as ET
from scipy.spatial.transform import Rotation as Rot
A=np.asarray
TMP=Path(os.environ.get("UH_TEMP","cache"))
CARRIER_DEPTH=62.
# SO101 03a actuator, mounting faces 31.80. Original RB9 uses 32.00.
F6_ADJUST=.20
WRIST_TO_FRAME=CARRIER_DEPTH-F6_ADJUST
FRAME_TIP=78.5
def T(*a):
 t=np.eye(4);t[:3,3]=a if len(a)==3 else a[0];return t
def R(ax,deg):
 t=np.eye(4);t[:3,:3]=Rot.from_euler(ax,deg,degrees=True).as_matrix();return t
def rr(x=(1,0,0),y=(0,1,0),z=None,p=(0,0,0)):
 t=T(p);t[:3,:3]=A([x,y,np.cross(x,y) if z is None else z]).T;return t
def inv(m):return np.linalg.inv(m)
def pts(m,vs):return A(vs)@m[:3,:3].T+m[:3,3]
def tf(o):
 t=T(np.round(np.fromstring(o.get("xyz"),sep=" ")*1000,4))
 a=np.fromstring(o.get("rpy"),sep=" ")*180/np.pi
 a=np.where(abs(a-np.round(a/90)*90)<.001,np.round(a/90)*90,a)
 return t@R("xyz",a)
U=ET.parse('01_inputs/101/so101_new_calib.urdf').getroot()
JN=['shoulder_pan','shoulder_lift','elbow_flex','wrist_flex','wrist_roll','gripper']
LN=['base_link','shoulder_link','upper_arm_link','lower_arm_link','wrist_link','gripper_link','moving_jaw_so101_v1_link']
J=[T(-38.8353,0,2.4)]
LIMIT=[]
for jn in JN:
 j=U.find('./joint[@name="'+jn+'"]')
 J.append(tf(j.find('origin')))
 LIMIT.append([math.degrees(float(j.find('limit').get(x))) for x in ['lower','upper']])
LIMIT=A(LIMIT).round(2)
def fk(q):
 nodes=[J[0]]
 for i,a in enumerate(q[:6]):nodes.append(nodes[-1]@J[i+1]@R('z',a))
 return nodes
def to_center(X):
 # XY offsets relative to the circular shoulder axis only
 return X
def visual(v):
 return Path(v.find('geometry/mesh').get('filename')).stem
visuals=[(i,visual(v),tf(v.find('origin'))) for i,n in enumerate(LN) for v in U.find('./link[@name="'+n+'"]').findall('visual')]
VL={key:m for i,key,m in visuals}
VM={i+1:m for i,key,m in visuals if key.startswith('sts')}
PC={
 'base':(0,'Base_SO101','base_so101_v2'),
 'basecap':(0,'Base_motor_holder_SO101','base_motor_holder_so101_v1'),
 'board':(0,'Seeedstudio_Mounting_Plate_SO101','waveshare_mounting_plate_so101_v2'),
 'shoulder':(1,'Rotation_Pitch_SO101','rotation_pitch_so101_v1'),
 'j2cap':(1,'Motor_holder_SO101_Base','motor_holder_so101_base_v1'),
 'upper':(2,'Upper_arm_SO101','upper_arm_so101_v1'),
 'fore':(3,'Under_arm_SO101','under_arm_so101_v1'),
 'j4cap':(3,'Motor_holder_SO101_Wrist','motor_holder_so101_wrist_v1'),
 'wrist':(4,'Wrist_Roll_Pitch_SO101','wrist_roll_pitch_so101_v2'),
 'roll':(5,'Wrist_Roll_SO101',R('x',180)),
 'handle':(5,'Handle_SO101',R('x',180)),
 'trigger':(6,'Trigger_SO101',R('z',140)@R('x',180)),
 'froll':(5,'Wrist_Roll_Follower_SO101','wrist_roll_follower_so101_v1'),
 'fjaw':(6,'Moving_Jaw_SO101','moving_jaw_so101_v1')
}
def pinfo(part):
 i,name,v=PC[part]
 return i,name,(VL[v] if isinstance(v,str) else v)
if __name__=='__main__':
 print("Joints and limits",LIMIT)
 print([(k,i) for i,k,m in visuals])
 for q in [[0]*6,[0,90,-90,0,0,0],[0,35,20,0,0,0]]:
  print(q)
  for n in fk(q):
   print(n[:3,3].round(3),n[:3,2].round(2))
  print(fk(q)[5][:3].round(2))
