"""RedBallSpawner: spawns a red ball (Solid sphere) of random size on the plant
every 30 simulated seconds.

Set the plant's `controller` field to "RedBallSpawner" (scene tree or PROTO default).
The plant must be a Robot with supervisor TRUE and an exposed `children` field
(PottedTreeRobot / PottedPlantRobot / your edited PottedPlant).
Uses only the standard library.

Time is simulation time, so fast-forward spawns balls faster in real time.
"""
import math
import random
from controller import Supervisor

# ---------- settings ----------
PLANT_DEF = "PLANT"          # DEF name of the plant in the world (falls back to this robot)
SPAWN_TARGET = "plant"       # "plant" = add to the plant's children, "world" = add to the world
SPAWN_INTERVAL_S = 30.0      # one ball every 30 simulated seconds
FIRST_SPAWN_S = 30.0         # time of the first ball
MAX_BALLS = 4                # 0 = no limit

MIN_RADIUS = 0.02            # random radius range (metres)
MAX_RADIUS = 0.08

# Where balls appear, relative to the plant's origin (defaults fit the potted tree crown).
POS_RADIUS_MIN = 0.10        # distance from the trunk
POS_RADIUS_MAX = 0.25
POS_Z_MIN = 0.80             # height range
POS_Z_MAX = 1.20

RED = (0.9, 0.05, 0.03)
RANDOM_SEED = None           # set a number (e.g. 42) for repeatable sizes and positions
# ------------------------------

if RANDOM_SEED is not None:
    random.seed(RANDOM_SEED)

robot = Supervisor()
timestep = int(robot.getBasicTimeStep())

plant = robot.getFromDef(PLANT_DEF) or robot.getSelf()
if plant is None:
    raise RuntimeError(f"Give the plant the DEF name {PLANT_DEF} in the world.")

if SPAWN_TARGET == "plant":
    target_field = plant.getField("children")
    if target_field is None:
        raise RuntimeError('The plant has no exposed "children" field.')
else:
    target_field = robot.getRoot().getField("children")


def spawn_red_ball(number):
    """Create one red ball with a random radius at a random spot around the crown."""
    radius = random.uniform(MIN_RADIUS, MAX_RADIUS)
    angle = random.uniform(0.0, 2.0 * math.pi)
    distance = random.uniform(POS_RADIUS_MIN, POS_RADIUS_MAX)
    x = distance * math.cos(angle)
    y = distance * math.sin(angle)
    z = random.uniform(POS_Z_MIN, POS_Z_MAX)

    if SPAWN_TARGET == "world":
        px, py, pz = plant.getPosition()
        x, y, z = x + px, y + py, z + pz

    description = f"""
    Solid {{
      translation {x:.4f} {y:.4f} {z:.4f}
      name "red_ball_{number}"
      children [
        Shape {{
          appearance PBRAppearance {{
            baseColor {RED[0]} {RED[1]} {RED[2]}
            roughness 0.4
            metalness 0
          }}
          geometry Sphere {{ radius {radius:.4f} subdivision 2 }}
        }}
      ]
    }}"""
    target_field.importMFNodeFromString(-1, description)
    return radius


count = 0
next_spawn = FIRST_SPAWN_S
print(f"[RedBallSpawner] One red ball every {SPAWN_INTERVAL_S:.0f} s "
      f"(radius {MIN_RADIUS}-{MAX_RADIUS} m), target: {SPAWN_TARGET}.")

while robot.step(timestep) != -1:
    now = robot.getTime()
    if now >= next_spawn and (MAX_BALLS == 0 or count < MAX_BALLS):
        count += 1
        radius = spawn_red_ball(count)
        next_spawn += SPAWN_INTERVAL_S
        print(f"[RedBallSpawner] t={now:.1f}s spawned red_ball_{count} (radius {radius * 100:.1f} cm)")
