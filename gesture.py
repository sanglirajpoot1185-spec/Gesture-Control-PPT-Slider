import cv2
import mediapipe as mp
import pyautogui
import time

# Initialize Webcam
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("❌ Error: Webcam not detected. Make sure it’s connected!")
    exit()

cap.set(3, 640)  # Width
cap.set(4, 480)  # Height

# Initialize MediaPipe Hand Tracking
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_draw = mp.solutions.drawing_utils

last_gesture_time = time.time()

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("❌ Error: Could not read from webcam.")
        continue

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            index = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            thumb = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]

            index_x, index_y = int(index.x * w), int(index.y * h)
            thumb_x, thumb_y = int(thumb.x * w), int(thumb.y * h)

            current_time = time.time()

            if current_time - last_gesture_time > 2:  # cooldown
                # LEFT side → Previous Slide
                if index_x < w // 4:
                    pyautogui.press('left')
                    print("⏪ Previous Slide")
                    last_gesture_time = current_time

                # RIGHT side → Next Slide
                elif index_x > 3 * w // 4:
                    pyautogui.press('right')
                    print("⏩ Next Slide")
                    last_gesture_time = current_time

                # UP → Start Slideshow
                elif index_y < h // 4:
                    pyautogui.press('f5')
                    print("🎬 Start Slideshow")
                    last_gesture_time = current_time

                # DOWN → Exit Slideshow
                elif index_y > 3 * h // 4:
                    pyautogui.press('esc')
                    print("🛑 Exit Slideshow")
                    last_gesture_time = current_time

                # Pinch (Index & Thumb close) → Zoom Out
                elif abs(index_x - thumb_x) < 40 and abs(index_y - thumb_y) < 40:
                    pyautogui.hotkey('ctrl', '-')
                    print("🔍 Zoom Out")
                    last_gesture_time = current_time

                # Spread (Index & Thumb far apart) → Zoom In
                elif abs(index_x - thumb_x) > 100 or abs(index_y - thumb_y) > 100:
                    pyautogui.hotkey('ctrl', '=')
                    print("🔎 Zoom In")
                    last_gesture_time = current_time

    cv2.imshow("🖐 PPT Slider with Zoom", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("🚀 Exited PPT Control")
