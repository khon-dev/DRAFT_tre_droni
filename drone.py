import asyncio
import time
 
from mavsdk import System
from mavsdk.offboard import OffboardError, VelocityBodyYawspeed
 
ADDRESS = "udp://:14540"  # mavsdk 1.4.1 "udpin://" ni tushunmaydi
OFF_TIMEOUT = 5.0     # qo'l ko'rinmasa shuncha soniyadan keyin qo'nadi
STALE = 0.5           # kamera qotib qolsa dron joyida turadi
 
 
async def set_velocity(drone, forward=0.0, right=0.0):
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(forward, right, 0.0, 0.0))
 
 
async def is_in_air(drone):
    async for value in drone.telemetry.in_air():
        return value
 
 
async def take_off(drone):
    if not await is_in_air(drone):
        await drone.action.arm()
        await drone.action.takeoff()
        await asyncio.sleep(8)  # balandlikka chiqishini kutamiz
    await set_velocity(drone)   # offboard'dan oldin setpoint shart
    await drone.offboard.start()
 
 
async def land(drone):
    try:
        await drone.offboard.stop()
    except OffboardError as e:
        print("Offboard stop:", e)
    await drone.action.land()
 
 
async def control(shared):
    drone = System()
    await drone.connect(system_address=ADDRESS)
 
    print("Dron kutilmoqda...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            break
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            break
    print("Tayyor. Uchish uchun ochiq kaftni ko'rsating.")
 
    flying = False
    while not shared["quit"]:
        now = time.time()
        status, forward, right = shared["cmd"]
        if now - shared["frame_time"] > STALE:
            status, forward, right = None, 0.0, 0.0
 
        try:
            if not flying and status == "takeoff":
                print("Uchish")
                await take_off(drone)
                flying = True
                shared["hand_time"] = time.time()
            elif flying and now - shared["hand_time"] > OFF_TIMEOUT:
                print("Qo'l yo'q, qo'nish")
                await land(drone)
                flying = False
            elif flying:
                # "move" bo'lmasa forward=right=0, ya'ni joyida turadi
                await set_velocity(drone, forward, right)
        except Exception as e:
            print("Dron xatosi:", e)
            await asyncio.sleep(1)
 
        await asyncio.sleep(0.05)
 
    if await is_in_air(drone):
        await land(drone)
 