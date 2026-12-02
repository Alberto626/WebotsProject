"""PlantSpawner: starter script for PottedPlantRobot.

Spawns small Solid tomatoes on the plant, one every SPAWN_INTERVAL_S seconds, and
turns them from green to red as they ripen. Edit or replace the logic below.
Uses only the standard library.

Where tomatoes are added (SPAWN_TARGET):
  "plant" -> into the plant's own 'children' field (positions are relative to the plant)
  "world" -> into the world's children (use this if Webots refuses the first option)
"""
import math
from controller import Supervisor

PLANT_DEF = "PLANT"          # DEF name given to the plant in the world (fallback: this robot)
SPAWN_TARGET = "plant"       # "plant" or "world"
MAX_TOMATOES = 6
SPAWN_INTERVAL_S = 3.0
RIPEN_AFTER_S = 8.0
TOMATO_RADIUS = 0.04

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


def tomato_position(index):
    """Local position (relative to the plant) for the n-th tomato: spiral up the stem."""
    angle = index * 2.4
    return [0.09 * math.cos(angle), 0.09 * math.sin(angle), 0.40 + 0.07 * index]


def spawn_tomato(index, color):
    """Add one tomato Solid. Returns the new node (or None on failure)."""
    x, y, z = tomato_position(index)
    if SPAWN_TARGET == "world":
        px, py, pz = plant.getPosition()
        x, y, z = x + px, y + py, z + pz
    description = f"""
    Solid {{
      translation {x:.4f} {y:.4f} {z:.4f}
      name "tomato_{index + 1}"
      children [
        Shape {{
          appearance PBRAppearance {{
            baseColor {color[0]} {color[1]} {color[2]}
            roughness 0.4
            metalness 0
          }}
          geometry Sphere {{ radius {TOMATO_RADIUS} subdivision 2 }}
        }}
      ]
    }}"""
    target_field.importMFNodeFromString(-1, description)
    return target_field.getMFNode(target_field.getCount() - 1)


GREEN = (0.2, 0.6, 0.15)
RED = (0.85, 0.05, 0.03)

tomatoes = []            # list of (node, spawn_time, ripened)
next_spawn = 1.0
print(f"[PlantSpawner] Spawning up to {MAX_TOMATOES} tomatoes into '{SPAWN_TARGET}'.")

while robot.step(timestep) != -1:
    now = robot.getTime()

    if len(tomatoes) < MAX_TOMATOES and now >= next_spawn:
        node = spawn_tomato(len(tomatoes), GREEN)
        tomatoes.append([node, now, False])
        next_spawn = now + SPAWN_INTERVAL_S
        print(f"[PlantSpawner] t={now:.1f}s spawned tomato {len(tomatoes)}")

    for item in tomatoes:
        node, born, ripe = item
        if not ripe and node is not None and now - born >= RIPEN_AFTER_S:
            # the Shape's appearance is the first child's first field chain
            shape = node.getField("children").getMFNode(0)
            color_field = shape.getField("appearance").getSFNode().getField("baseColor")
            color_field.setSFColor(list(RED))
            item[2] = True
            print(f"[PlantSpawner] t={now:.1f}s a tomato ripened")
