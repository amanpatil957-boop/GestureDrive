
import cv2
import mediapipe as mp
import math

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

# Initialize hand detection
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.6
)

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Error: Webcam not found!")
    exit()

print("GestureDrive AI - Gesture Recognition")
print("Press Q to quit.")

def distance(point1, point2):
    return math.sqrt(
        (point1.x - point2.x) ** 2 +
        (point1.y - point2.y) ** 2
    )

def recognize_gesture(hand):
    landmarks = hand.landmark

    # Finger tip and PIP joint indices
    fingers = [
        (8, 6),    # Index
        (12, 10), # Middle
        (16, 14), # Ring
        (20, 18)  # Little
    ]

    # Detect extended fingers
    extended = []

    for tip, pip in fingers:
        extended.append(landmarks[tip].y < landmarks[pip].y)

    index, middle, ring, little = extended

    # Thumb extension based on distance from palm
    thumb_extended = (
        distance(landmarks[4], landmarks[2]) >
        distance(landmarks[3], landmarks[2]) * 1.2
    )

    # Gesture classification
    if thumb_extended and not any(extended):
        return "NITRO - THUMBS UP"

    if all(extended) and thumb_extended:
        return "ACCELERATE - OPEN PALM"

    if not any(extended) and not thumb_extended:
        return "BRAKE - FIST"

    if index and middle and not ring and not little:
        return "PAUSE - PEACE SIGN"

    return "GESTURE NOT RECOGNIZED"


while True:

    success, frame = camera.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    result = hands.process(rgb)

    gesture = "NO HAND DETECTED"

    if result.multi_hand_landmarks:

        for hand_landmarks in result.multi_hand_landmarks:

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            gesture = recognize_gesture(hand_landmarks)

    # Display recognized gesture
    cv2.rectangle(frame, (0, 0), (650, 80), (30, 30, 30), -1)

    cv2.putText(
        frame,
        gesture,
        (15, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow("GestureDrive AI - Gesture Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
hands.close()
cv2.destroyAllWindows()

print("Gesture recognition stopped.")
