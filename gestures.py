import math
 
SPEED = 1.0       # m/s
MIN_LEN = 0.06
 
 
def dist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)
 
 
def finger_open(lm, tip, pip):
    return dist(lm[tip], lm[0]) > dist(lm[pip], lm[0])
 
 
def get_command(lm, aspect):
    """(status, oldinga m/s, o'ngga m/s) qaytaradi"""
    idx, mid, ring, pinky = (finger_open(lm, t, t - 2) for t in (8, 12, 16, 20))
 
    if not (idx or mid or ring or pinky):
        return "stop", 0.0, 0.0
    if idx and mid and ring and pinky:
        return "takeoff", 0.0, 0.0
    if idx and not (mid or ring or pinky):
        dx = (lm[8].x - lm[5].x) * aspect
        dy = lm[5].y - lm[8].y  # rasmda y pastga o'sadi, shuning uchun teskari
        if math.hypot(dx, dy) < MIN_LEN:
            return None, 0.0, 0.0
        step = math.radians(22.5)  # 16 ta yo'nalish
        a = round(math.atan2(dy, dx) / step) * step
        return "move", round(SPEED * math.sin(a), 2), round(SPEED * math.cos(a), 2)
    return None, 0.0, 0.0
 