"""Integral bridge for the SO-ARM103 L10/F10 turret, in millimetres in the part STEP axes."""
import cadquery as cq

# Sections along the fork, (y, -x, z, radius). Sink both ends into existing material.
# Route the heel outwards, away from the yaw servo and its stationary cable cover.
SECTIONS = (
    (6.9, 43.70, .75, 1.45),
    (8.5, 41.93, .46, 3.10),
    (10.1, 41.27, .31, 3.22),
    (12.6, 40.91, .30, 2.89),
    (15.0, 40.74, .29, 3.05),
    (16.5, 40.42, .28, 3.18),
    (18.0, 40.22, .27, 2.81),
    (19.6, 40.22, .27, 2.13),
)
def rib():
    return cq.Solid.makeLoft([cq.Wire.makeCircle(r,(-x,y,z),(0,1,0))
                              for y,x,z,r in SECTIONS],ruled=False)
def bridge(shape):
    solid=shape.fuse(rib()).clean()
    assert len(solid.Solids())==1 and solid.isValid()
    return solid.Solids()[0]
