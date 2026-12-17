"""Material identification colours shared by the neutral CAD, technical figures and viewer.
A plate uses one PETG spool. Do not interpret these shades as an AMS prescription.
"""
from frames import *
PALETTE={
 'leader':'#9274CD','follower':'#51C7A6','tool':'#FA974F','drive':'#F5DEBA','guide':'#27455D',
 'housing':'#26303F','dark':'#161E2B','power':'#788591','idler':'#495867','circuit':'#167D72',
 'metal':'#BBC5CD','screw':'#525F6E','cap':'#E0C588','plug':'#E5E7EA','bus':'#2E3845',
 'cam':'#20B5EA','sample':'#DBB266','test':'#DFCCA4','station':'#9BB3C4','steel':'#A4AFBA'}
SHOW=np.array([0.,-17.,18.,30.,2.789,41.475])
def rgb(s):
 c=PALETTE.get(s,s).lstrip('#')
 return np.array([int(c[i:i+2],16)/255. for i in range(0,6,2)])
def paint_id(k,v):
 g=v['group']
 if g=='test':return 'test'
 if g=='PETG':
  if k.startswith(('F50','F52','F60','F61','F62','F63','F64','F65')):return 'tool'
  return 'leader' if k[0]=='L' else 'follower'
 if g=='PCB':
  suffix=k.split('_')[-1]
  if suffix in ('USB','jackS1','jackS2'):return 'metal'
  if suffix in ('tails0','tails1'):return 'cap'
  if suffix=='board':return 'circuit'
  if suffix in ('socket','socket3'):return 'plug'
  return 'dark'
 if g=='motor' or k=='F6servo13':return 'housing'
 if k=='F6servo18':return 'bus'
 if k=='F6horn' or g=='drive':return 'power'
 if g=='idler':return 'idler'
 if k.startswith(('rail','bearing1','bearing2')):return 'metal'
 return 'screw'
def tag(a):return 'Leader' if a=='L' else 'Follower'
def readable(k,v):
 if v['group']=='PETG':
  from build import desc
  return k+'  '+desc(k,v)
 return k
