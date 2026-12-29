import json
import omni.usd
from pxr import Usd, UsdGeom, UsdPhysics, Gf

SCENARIO = 'clutter'   # clear, blocked_aisle or clutter

with open(f'/home/praj/robofleet/scenarios/{SCENARIO}.json') as f:
    scenario = json.load(f)

stage = omni.usd.get_context().get_stage()

with Usd.EditContext(stage, stage.GetSessionLayer()):
    stage.RemovePrim('/World/Scenario')            # clear the last one
    for i, box in enumerate(scenario['boxes']):
        cube = UsdGeom.Cube.Define(stage, f'/World/Scenario/box_{i}')
        cube.CreateSizeAttr(1.0)
        xform = UsdGeom.XformCommonAPI(cube)
        xform.SetTranslate(Gf.Vec3d(box['x'], box['y'], 0.5))
        xform.SetScale(Gf.Vec3f(box['size_x'], box['size_y'], 1.0))
        UsdPhysics.CollisionAPI.Apply(cube.GetPrim())

print(f"Loaded {SCENARIO}: {len(scenario['boxes'])} boxes")
