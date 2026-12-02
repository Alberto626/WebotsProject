"""Greenhouse sprinkler controller (4 rotary nozzles).

Sprays and spins the nozzle heads when the irrigation system commands the pump ON
("pump_on=1" in the customData of the DEF IRRIGATION_SYSTEM robot, the same signal
the soil sensor uses). If that robot is not in the world, it runs a demo cycle.
Uses only the standard library.
"""
import math
from controller import Supervisor

SPRINKLER_DEF = "SPRINKLER"        # DEF name given to the SprinklerSystem in the world
SOURCE_DEF = "IRRIGATION_SYSTEM"   # robot whose customData carries pump_on=0/1
DEMO_PERIOD_S = 20.0               # used only when no IRRIGATION_SYSTEM exists
DEMO_ON_S = 6.0
TRANSPARENCY_OFF = 1.0             # water invisible
TRANSPARENCY_ON = 0.25             # thin water jets: fairly opaque
SPIN_RATE_RAD_S = 5.0              # about one turn every 1.25 s
NOZZLE_COUNT = 4

robot = Supervisor()
timestep = int(robot.getBasicTimeStep())

node = robot.getFromDef(SPRINKLER_DEF)
if node is None:
    node = robot.getSelf()
spray_field = node.getField("sprayTransparency") if node is not None else None
if spray_field is None:
    raise RuntimeError(
        f'Could not access "sprayTransparency". Give the SprinklerSystem '
        f'node the DEF name {SPRINKLER_DEF} in the world.'
    )

spin_fields = [node.getField(f"spin{i}") for i in range(1, NOZZLE_COUNT + 1)]
if any(f is None for f in spin_fields):
    print("[Sprinkler] spin fields not found (old PROTO?): heads will not rotate.")
    spin_fields = []

source = robot.getFromDef(SOURCE_DEF)
command_field = source.getField("customData") if source is not None else None
led = robot.getDevice("pump_led")

if command_field is None:
    print(f"[Sprinkler] {SOURCE_DEF} not found: running demo cycle "
          f"({DEMO_ON_S:.0f}s ON every {DEMO_PERIOD_S:.0f}s).")
else:
    print(f"[Sprinkler] Following pump command from {SOURCE_DEF}.")

was_on = None
angle = 0.0
step = 0
while robot.step(timestep) != -1:
    step += 1
    now = robot.getTime()

    if command_field is not None:
        pump_on = command_field.getSFString() == "pump_on=1"
    else:
        pump_on = (now % DEMO_PERIOD_S) < DEMO_ON_S

    if pump_on != was_on:
        was_on = pump_on
        if led is not None:
            led.set(1 if pump_on else 0)
        print(f"[Sprinkler] t={now:.1f}s pump {'ON' if pump_on else 'OFF'}")

    if pump_on:
        angle = (angle + SPIN_RATE_RAD_S * timestep / 1000.0) % (2 * math.pi)

    # Update the visuals every other step.
    if step % 2 == 0 or not pump_on:
        spray_field.setSFFloat(TRANSPARENCY_ON if pump_on else TRANSPARENCY_OFF)
        for i, field in enumerate(spin_fields):
            # alternate the spin direction between neighbouring nozzles
            field.setSFRotation([0, 0, 1, angle if i % 2 == 0 else -angle])
