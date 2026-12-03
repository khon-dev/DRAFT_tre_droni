import cv2
import mediapipe as mp
import math

HEADLESS = False      # Pi'da monitor bo'lmasa True qiling (oyna chiqarmaydi)
MIN_LEN = 0.06        # vektor shundan qisqa bo'lsa "yo'nalish yo'q"
CONFIRM_FRAMES = 4    # bir xil yo'nalish ketma-ket nechta kadr takrorlansa qabul qilinadi

hands = mp.solutions.hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.6,
)
draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)


def get_direction(lm):
    base, tip = lm[5], lm[8]          # ko'rsatkich barmoq asosi va uchi
    dx, dy = tip.x - base.x, tip.y - base.y

    angle = math.degrees(math.atan2(dy, dx))

    if (dx * dx + dy * dy) ** 0.5 < MIN_LEN:
        return None
    
    return angle, "tepaga "


last_printed = None
candidate, count = None, 0

while True:
    ok, frame = cap.read()
    if not ok:
        print("Could not get image from camera")
        break

    frame = cv2.flip(frame, 1)        # ko'zgu: qo'lingizni o'ng tomonga cho'zsangiz "ong" chiqadi
    res = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

    direction = None
    if res.multi_hand_landmarks:
        hand = res.multi_hand_landmarks[0]
        direction, angle = get_direction(hand.landmark)
        angle 
        if not HEADLESS:
            draw.draw_landmarks(frame, hand, mp.solutions.hands.HAND_CONNECTIONS)

    
     
    # Barqarorlashtirish: bir xil yo'nalish ketma-ket bir necha kadr bo'lsa qabul qilamiz
    if direction == candidate:
        count += 1
    else:
        candidate, count = direction, 1

    if count == CONFIRM_FRAMES and candidate != last_printed:
        last_printed = (candidate, " " , angle)
        print(f"{candidate}: {angle:.2f}°")
        # print(candidate if candidate else "no hand / direction is not recognized ")

    if not HEADLESS:
        cv2.putText(frame, str(last_printed), (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Hand", frame)
        if cv2.waitKey(1) & 0xFF == 27:   # ESC
            break

cap.release()
cv2.destroyAllWindows()