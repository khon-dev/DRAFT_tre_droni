import cv2
import mediapipe as mp
import math

HEADLESS = False      # Pi'da monitor bölmasa True qiling (oyna chiqarmaydi)
MIN_LEN = 0.06        # vektor shundan qisqa bo'lsa "yo'nalish yo'q"
CONFIRM_FRAMES = 4    # bir xil yo'nalish ketma-ket nechta kadr takrorlansa qabul qilinadi

hands = mp.solutions.hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.6,
)
draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1080)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)


def get_angle(lm):
    base, tip = lm[5], lm[8]          # körsatkich barmoq tagi va uçi
    dx, dy = tip.x - base.x, tip.y - base.y


    angle = math.degrees(math.atan2(dy, dx)) % 360
    if (dx * dx + dy * dy) ** 0.5 < MIN_LEN:
        return None        
    return angle


def get_direction(angle):

    directions = {
        "right": 0,
        "forward": 0,
        "left": 0,
        "backward": 0
    }

    if angle is None:
        return None

    if 0 <= angle < 12 or 348 <= angle < 360:
        directions["right"] = 100

    elif 12 <= angle < 34:
        directions["right"] = 100
        directions["forward"] = 50

    elif 34 <= angle < 56:
        directions["right"] = 100
        directions["forward"] = 100

    elif 56 <= angle < 78:
        directions["right"] = 50
        directions["forward"] = 100

    elif 78 <= angle < 102:
        directions["forward"] = 100

    elif 102 <= angle < 124:
        directions["left"] = 50
        directions["forward"] = 100

    elif 124 <= angle < 146:
        directions["left"] = 100
        directions["forward"] = 100

    elif 146 <= angle < 168:
        directions["left"] = 100
        directions["forward"] = 50

    elif 168 <= angle < 192:
        directions["left"] = 100

    elif 192 <= angle < 214:
        directions["left"] = 100
        directions["backward"] = 50

    elif 214 <= angle < 236:
        directions["left"] = 100
        directions["backward"] = 100

    elif 236 <= angle < 258:
        directions["left"] = 50
        directions["backward"] = 100

    elif 258 <= angle < 282:
        directions["backward"] = 100

    elif 282 <= angle < 304:
        directions["right"] = 50
        directions["backward"] = 100

    elif 304 <= angle < 326:
        directions["right"] = 100
        directions["backward"] = 100

    elif 326 <= angle < 348:
        directions["right"] = 100
        directions["backward"] = 50

    return directions



while True:
    ok, frame = cap.read()
    if not ok:
        print("Could not get image from camera")
        break

    frame = cv2.flip(frame, 1) 
    res = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

    angle = None 
    if res.multi_hand_landmarks:
        hand = res.multi_hand_landmarks[0]
        angle = get_angle(hand.landmark)
        if not HEADLESS:
            draw.draw_landmarks(frame, hand, mp.solutions.hands.HAND_CONNECTIONS)

    
    
     
    last_printed = get_direction(angle)
    if not HEADLESS:
        cv2.putText(frame, str(last_printed), (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Hand", frame)
        
        if cv2.waitKey(1) & 0xFF == 27:   # ESC
            break

cap.release()
cv2.destroyAllWindows()