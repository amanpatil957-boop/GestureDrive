
import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Error: Could not access webcam.")
    exit()

print("GestureDrive AI - Palm Tracking Started!")
print("Move your palm left, right, up and down.")
print("Press Q to quit.")

while True:
    success, frame = camera.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    height, width, _ = frame.shape

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)

    if result.multi_hand_landmarks:

        for hand_landmarks in result.multi_hand_landmarks:

            # Draw hand landmarks
            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            # Calculate palm center using landmarks 0, 5, 9, 13 and 17
            palm_points = [0, 5, 9, 13, 17]

            center_x = sum(
                hand_landmarks.landmark[i].x
                for i in palm_points
            ) / len(palm_points)

            center_y = sum(
                hand_landmarks.landmark[i].y
                for i in palm_points
            ) / len(palm_points)

            # Convert normalized coordinates to pixels
            palm_x = int(center_x * width)
            palm_y = int(center_y * height)

            # Draw palm center
            cv2.circle(
                frame,
                (palm_x, palm_y),
                12,
                (0, 0, 255),
                -1
            )

            # Display coordinates
            cv2.putText(
                frame,
                f"Palm X: {center_x:.2f}",
                (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Palm Y: {center_y:.2f}",
                (20, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

    else:
        cv2.putText(
            frame,
            "Hand not detected",
            (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )

    cv2.imshow("GestureDrive AI - Palm Tracking", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
hands.close()
cv2.destroyAllWindows()

print("Palm tracking stopped.")
