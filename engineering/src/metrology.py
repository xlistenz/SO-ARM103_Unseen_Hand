"""Compare B-rep and mesh volumes. Use Gauss–Kronrod for trimmed curved solids
where the ordinary fixed-order estimate and the polyhedral volume differ.
All units are mm³. Both estimates are reported, not used for the bill of mass."""
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
def integrate(s):
 g=GProp_GProps()
 estimate=BRepGProp.VolumePropertiesGK_s(s.wrapped,g,2.e-7,True,True,False,False,False)
 assert estimate>=0 and g.Mass()>0,(estimate,g.Mass())
 return g.Mass(),estimate
def compare(source,reloaded,ref,k):
 direct=source.Volume();v=sum(i.Volume() for i in reloaded)
 use=abs(direct/ref-1)>.0015 or abs(v/direct-1)>1.e-5 or k in ('L51','L20','L30','F20','F30')
 if use:
  a,e=integrate(source);x=[integrate(s) for s in reloaded];b=sum(i[0] for i in x)
 else:a=direct;b=v;e=0.
 return dict(CAD_volume_mm3=a,STEP_volume_mm3=b,STEP_relative_error=abs(b/a-1),integrator='Gauss-Kronrod' if use else 'OCCT',fixed_order_mm3=direct,estimated_integration_error=e,step_vs_stl_relative=abs(b/ref-1.))
