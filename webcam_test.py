
import cv2

# Open the default laptop webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Error: Could not access webcam.")
    exit()

print("Webcam connected successfully!")
print("Press Q to close the webcam window.")

while True:
    success, frame = camera.read()

    if not success:
        print("Could not read webcam frame.")
        break

    # Mirror the camera view
    frame = cv2.flip(frame, 1)

    cv2.putText(
        frame,
        "GestureDrive AI - Webcam Test",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow("GestureDrive AI", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
