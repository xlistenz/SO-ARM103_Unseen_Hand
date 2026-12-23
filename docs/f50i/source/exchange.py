"""Export reference assemblies without duplicating the original F50."""
from solid import *
from fittings import *
from release import OUT,dest,cp
def color(h):
 return cq.Color(*[int(h[i:i+2],16)/255 for i in (0,2,4)],1.,True)
def camera_ref():
 a=cq.Assembly(name='B201_Reference_only')
 for k,(s,c)in board_parts().items():a.add(s,name=k,color=color(c))
 for k,(s,c,g)in fitting_set().items():a.add(s,name=k,color=color('D69A46' if c=='brass' else 'B7C1CC'))
 return a
def bounds(s):
 b=s.BoundingBox()
 return np.array([[b.xmin,b.ymin,b.zmin],[b.xmax,b.ymax,b.zmax]])
def write(a,path,ns):
 p=TMP/path.name
 print('writing',p.name,flush=True);a.export(str(p),exportType='STEP',mode='default')
 x=cq.Assembly.importStep(str(p))
 s=x.toCompound();solids=s.Solids()
 assert len(solids)==ns,(len(solids),ns)
 errs=[i for i,q in enumerate(solids) if not q.isValid()]
 assert not errs,(p.name,errs)
 variants=[q for q in x.objects if q.split('/')[-1].startswith('F50')]
 assert len(variants)==1,variants
 item=x.objects[variants[0]]
 print('F50I',item.name,item.loc.toTuple(),flush=True)
 assert 'F50I' in item.name and item.color
 box=bounds(item.toCompound());ref=bounds(from_step(TMP/'combined.step'))
 assert np.max(abs(box-ref))<.02,(box,ref)
 result={'checked_solids':len(solids),'invalid':errs,'box_mm':bounds(s),'mount_parts':variants,'sRGB':item.color.toTuple()[:3],'F50I_installed_bounds':box}
 print(path.name,ns,'valid, single F50I',flush=True)
 cp(p,path);return result
def main():
 check={};dest('verification')
 n='F50I-B201 integrated carrier'
 native=from_step(TMP/'F50I_seam.step')
 r=cq.Assembly(name='B201_F50I_reference')
 r.add(native,name=n,color=color('FC913A'),loc=cq.Location(cq.Vector(0,0,.20)))
 r.add(camera_ref(),name='Camera_posts_hardware')
 name='F50I_B201_Hardware_Reference.step'
 check[name]=write(r,dest('reference')/name,1+12)
 original=cq.Assembly.importStep(str(C/'UH02H_ParallelTool.step'))
 g=original.children[0];print('Frame',original.loc.toTuple(),g.loc.toTuple(),flush=True)
 count=len(original.toCompound().Solids())
 p=cq.Assembly(name='SO103_Gripper_Camera_40mm')
 names=[]
 for ob in g.children:
  if ob.name.startswith('F50'):
   names.append(n)
   p.add(native,name=n,color=color('FC913A'),loc=ob.loc)
  else:p.add(ob,name=ob.name)
 assert names==[n]
 p.add(camera_ref(),name='Purchased_reference')
 name='SO103_F50I_Gripper_40mm.step'
 check[name]=write(p,dest('reference')/name,count+12)
 save(dest('verification')/'step.json',check)
if __name__=='__main__':main()
