import asyncio
import threading
import time
 
import cv2
import mediapipe as mp
 
from drone import control
from gestures import get_command
 
CONFIRM_FRAMES = 4
 
# Kamera (asosiy oqim) va dron (ikkinchi oqim) o'rtasidagi umumiy holat
shared = {"cmd": (None, 0.0, 0.0), "frame_time": 0.0,
          "hand_time": 0.0, "quit": False}
 
 
def main():
    hands = mp.solutions.hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.6,
    )
    cap = cv2.VideoCapture(0)
    worker = threading.Thread(target=lambda: asyncio.run(control(shared)))
    worker.start()
 
    last, count = None, 0
    try:
        while worker.is_alive():
            ok, frame = cap.read()
            if not ok:
                time.sleep(0.05)
                continue
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]
            res = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
 
            cmd = (None, 0.0, 0.0)
            if res.multi_hand_landmarks:
                hand = res.multi_hand_landmarks[0]
                shared["hand_time"] = time.time()
                cmd = get_command(hand.landmark, w / h)
                mp.solutions.drawing_utils.draw_landmarks(
                    frame, hand, mp.solutions.hands.HAND_CONNECTIONS)
 
            # bir xil buyruq ketma-ket kelsagina qabul qilinadi
            count = count + 1 if cmd == last else 1
            last = cmd
            if count >= CONFIRM_FRAMES:
                shared["cmd"] = cmd
            shared["frame_time"] = time.time()
 
            cv2.putText(frame, str(shared["cmd"]), (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.imshow("Hand", frame)
            if cv2.waitKey(1) & 0xFF == 27:  # ESC
                break
    finally:
        shared["quit"] = True
        worker.join(timeout=10)
        cap.release()
        cv2.destroyAllWindows()
 
 
if __name__ == "__main__":
    main()
 




# import cv2
# import mediapipe as mp
# import math
# import time

# # 1. agar qölni körmasa / rasim öqimasa 5 soniyadan keyin toxtaş / bajarildi 
# # 1.1. dron agar qölni körmasa 5 soniyadan keyin off qilyapti lekin oçiq qölni körsa 
# # bu u uçun off qilişi uçun sabab bölmayapti
# # 2. dron yurganda önga kadr önga çapga buriladi va bu barmoqni burçagini özgartiradi 
# # şuni yeçimini topiş 
# # 3. 

# HEADLESS = False      # Pi'da monitor bölmasa True qiling (oyna çiqarmaydi)
# MIN_LEN = 0.06        # vektor shundan qisqa bölsa "yönalish yöq"
# CONFIRM_FRAMES = 4    # bir xil yönaliş ketma-ket neçta kadr takrorlansa qabul qilinadi

# hands = mp.solutions.hands.Hands(
#     max_num_hands=1,
#     min_detection_confidence=0.7,
#     min_tracking_confidence=0.6,
# )
# draw = mp.solutions.drawing_utils

# cap = cv2.VideoCapture(0)
# cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1080)
# cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# prev_time = time.time()
# fps = 0

# ##################
# # yönalişni oliş #
# ##################

# def get_direction(angle):

#     directions = {
#         "right": 0,
#         "forward": 0,
#         "left": 0,
#         "backward": 0
#     }

#     if angle is None:
#         return None

#     if 0 <= angle < 12 or 348 <= angle < 360:
#         directions["right"] = 100

#     elif 12 <= angle < 34:
#         directions["right"] = 100
#         directions["forward"] = 50

#     elif 34 <= angle < 56:
#         directions["right"] = 100
#         directions["forward"] = 100

#     elif 56 <= angle < 78:
#         directions["right"] = 50
#         directions["forward"] = 100

#     elif 78 <= angle < 102:
#         directions["forward"] = 100

#     elif 102 <= angle < 124:
#         directions["left"] = 50
#         directions["forward"] = 100

#     elif 124 <= angle < 146:
#         directions["left"] = 100
#         directions["forward"] = 100

#     elif 146 <= angle < 168:
#         directions["left"] = 100
#         directions["forward"] = 50

#     elif 168 <= angle < 192:
#         directions["left"] = 100

#     elif 192 <= angle < 214:
#         directions["left"] = 100
#         directions["backward"] = 50

#     elif 214 <= angle < 236:
#         directions["left"] = 100
#         directions["backward"] = 100

#     elif 236 <= angle < 258:
#         directions["left"] = 50
#         directions["backward"] = 100

#     elif 258 <= angle < 282:
#         directions["backward"] = 100

#     elif 282 <= angle < 304:
#         directions["right"] = 50
#         directions["backward"] = 100

#     elif 304 <= angle < 326:
#         directions["right"] = 100
#         directions["backward"] = 100

#     elif 326 <= angle < 348:
#         directions["right"] = 100
#         directions["backward"] = 50

#     return directions

# # yordamçi funktsiyalar 
# def dist(a, b):
#     return math.hypot(a.x - b.x, a.y - b.y)
# def finger_open(lm, tip, pip):
#     return dist(lm[tip], lm[0]) > dist(lm[pip], lm[0])

# ###############
# # nima qilişi #
# ###############
# # ikkta narsa qaytaradi 1 nima qilişi masalan muşt bölsa "stop", va None 
# # agar körsatkiç barmoqni işlatsa "move" va direction qaytaradi, bölmasam None, None 
# def get_status(lm=None, off_status=False):
#     if off_status:
#         return "off", None
#     idx   = finger_open(lm, 8, 6)
#     mid   = finger_open(lm, 12, 10)
#     ring  = finger_open(lm, 16, 14)
#     pinky = finger_open(lm, 20, 18)

#     # muşt
#     if not (idx or mid or ring or pinky):
#         return "stop", None

#     # faqat körsatkiç
#     if idx and not (mid or ring or pinky):
#         dx, dy = lm[8].x - lm[5].x, lm[8].y - lm[5].y
#         if math.hypot(dx, dy) < MIN_LEN:
#             return None, None
#         angle = math.degrees(math.atan2(dy, dx)) % 360
#         return "move", get_direction(angle)

#     return None, None

# #############
# # main loop #
# #############

# OFF_TIMEOUT = 5.0  

# now = time.time()
# prev_time = now
# last_frame_time = now     # kameradan oxirgi kadr kelgan vaqt
# last_hand_time = now      # qöl oxirgi marta köringan vaqt
# is_off = False
# last_state = None  

# while True:
#     now = time.time()
#     ok, frame = cap.read()

#     # --- 1) kamera tekshiruvi ---
#     if not ok:
#         if now - last_frame_time > OFF_TIMEOUT and not is_off:
#             get_status(off_status=True)
#             is_off = True
#         time.sleep(0.05)
#         continue
#     last_frame_time = now

#     fps = 1 / max(now - prev_time, 1e-6)
#     prev_time = now

#     if not ok:
#         print("Could not get image from camera")
#         break

#     frame = cv2.flip(frame, 1) 
#     res = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

#     ########################
#     # qölni topiş va çiziş #
#     ########################
#     status, direction = None, None  
#     if res.multi_hand_landmarks:
#         hand = res.multi_hand_landmarks[0]
#         last_hand_time = now   
#         is_off = False 
#         status, direction = get_status(lm=hand.landmark)
#         if not HEADLESS:
#             draw.draw_landmarks(frame, hand, mp.solutions.hands.HAND_CONNECTIONS)
#     elif now - last_hand_time > OFF_TIMEOUT and not is_off:   
#         status, direction = get_status(off_status=True)
#         is_off = True   
     
    
#     if not HEADLESS:
#         # status çiqaradi 
#         cv2.putText(frame, str(status), (10, 40),
#                     cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
#         # direction çiqaradi 
#         cv2.putText(frame, str(direction), (10, 80),
#                             cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)        
#         # FPS çiqaryapti
#         cv2.putText(frame, f"FPS: {fps:.1f}", (10, 120),
#             cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
#         cv2.imshow("Hand", frame)

#         cv2.putText(frame, f"OFF: {is_off}", (10, 160),
#             cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
#         cv2.imshow("Hand", frame)
        
#         if cv2.waitKey(1) & 0xFF == 27:   # ESC
#             break

# cap.release()
# cv2.destroyAllWindows()










