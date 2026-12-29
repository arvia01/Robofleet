import argparse
import json
from pathlib import Path

from isaacsim import SimulationApp

parser = argparse.ArgumentParser()
parser.add_argument('scenario', choices=['clear', 'blocked_aisle', 'clutter'])
args = parser.parse_args()

# Isaac must start before we import its other modules
simulation_app = SimulationApp({'headless': False})

import omni.usd
import isaacsim.core.experimental.utils.app as app_utils
from isaacsim.core.experimental.utils.app import enable_extension
from isaacsim.core.experimental.utils.stage import is_stage_loading
from isaacsim.core.simulation_manager import SimulationManager
from isaacsim.storage.native import get_assets_root_path
from pxr import Usd, UsdGeom, UsdPhysics, Gf

enable_extension('isaacsim.ros2.bridge')
simulation_app.update()

# Load the warehouse
usd = get_assets_root_path() + '/Isaac/Samples/ROS2/Scenario/carter_warehouse_navigation.usd'
omni.usd.get_context().open_stage(usd, None)
simulation_app.update()
simulation_app.update()
while is_stage_loading():
    simulation_app.update()

# Add the scenario's boxes
path = Path(__file__).parent.parent / 'scenarios' / f'{args.scenario}.json'
boxes = json.loads(path.read_text())['boxes']
stage = omni.usd.get_context().get_stage()
with Usd.EditContext(stage, stage.GetSessionLayer()):
    for i, box in enumerate(boxes):
        cube = UsdGeom.Cube.Define(stage, f'/World/Scenario/box_{i}')
        cube.CreateSizeAttr(1.0)
        xform = UsdGeom.XformCommonAPI(cube)
        xform.SetTranslate(Gf.Vec3d(box['x'], box['y'], 0.5))
        xform.SetScale(Gf.Vec3f(box['size_x'], box['size_y'], 1.0))
        UsdPhysics.CollisionAPI.Apply(cube.GetPrim())

SimulationManager.setup_simulation(dt=1.0 / 60.0, device='cpu')
app_utils.play()
print(f'READY: {args.scenario} with {len(boxes)} boxes', flush=True)

while simulation_app.is_running():
    simulation_app.update()

app_utils.stop()
simulation_app.close()
