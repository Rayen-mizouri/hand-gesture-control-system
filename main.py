import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time
import math
import subprocess
from screen_brightness_control import set_brightness, get_brightness

pyautogui.FAILSAFE = False

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)  
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)


cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 60)

pTime = 0
last_action_time = 0
last_mouse_x, last_mouse_y = 0, 0
mouse_smoothing = 0.7  
mouse_sensitivity = 2.0  

def calculate_distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

def fingers_up(landmarks):
    tips_ids = [4, 8, 12, 16, 20]
    fingers = []    

    
    if landmarks[tips_ids[0]][0] > landmarks[tips_ids[0] - 1][0]:
        fingers.append(1)
    else:
        fingers.append(0)

    
    for i in range(1, 5):
        if landmarks[tips_ids[i]][1] < landmarks[tips_ids[i] - 2][1]:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    landmark_list = []
    all_hands_landmarks = []

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            h, w, c = img.shape
            hand_landmarks = []
            for id, lm in enumerate(handLms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                hand_landmarks.append((cx, cy))
            
            all_hands_landmarks.append(hand_landmarks)
            landmark_list.extend(hand_landmarks)

            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

        
        hands_fingers = []
        for hand_landmarks in all_hands_landmarks:
            fingers = fingers_up(hand_landmarks)
            hands_fingers.append(fingers)

        if landmark_list:
            
            if len(hands_fingers) == 1:
                fingers = hands_fingers[0]

                
                if fingers == [0, 0, 0, 0, 0]:
                    if time.time() - last_action_time > 1:
                        pyautogui.press('space')
                        print("Play / Pause")
                        last_action_time = time.time()

               
                if fingers == [0, 1, 1, 0, 0]:
                    if time.time() - last_action_time > 1:
                        screenshot = pyautogui.screenshot()
                        screenshot.save(f"screenshot_{int(time.time())}.png")
                        print("Screenshot Saved")
                        last_action_time = time.time()

               
                if fingers == [1, 0, 0, 0, 0]:
                    if time.time() - last_action_time > 0.5:
                        pyautogui.press("volumeup")
                        print("Volume Up")
                        last_action_time = time.time()

                
                if fingers == [0, 0, 0, 0, 1]:
                    if time.time() - last_action_time > 0.5:
                        pyautogui.press("volumedown")
                        print("Volume Down")
                        last_action_time = time.time()

                
                if fingers == [0, 1, 0, 0, 0]:
                    screen_w, screen_h = pyautogui.size()
                    x = np.interp(all_hands_landmarks[0][8][0], [0, w], [0, screen_w])
                    y = np.interp(all_hands_landmarks[0][8][1], [0, h], [0, screen_h])
                    
                    
                    center_x, center_y = screen_w / 2, screen_h / 2
                    x = center_x + (x - center_x) * mouse_sensitivity
                    y = center_y + (y - center_y) * mouse_sensitivity
                    
                    
                    x = max(0, min(screen_w - 1, x))
                    y = max(0, min(screen_h - 1, y))
                    
                    
                    x = int(last_mouse_x * mouse_smoothing + x * (1 - mouse_smoothing))
                    y = int(last_mouse_y * mouse_smoothing + y * (1 - mouse_smoothing))
                    
                    last_mouse_x = x
                    last_mouse_y = y
                    
                    pyautogui.moveTo(x, y)

                
                if fingers == [1, 1, 1, 1, 1]:
                    palm_center_x = all_hands_landmarks[0][9][0]  
                    
                   
                    if palm_center_x < w / 2:
                        current_brightness = get_brightness()[0]
                        new_brightness = max(10, current_brightness - 5)
                        set_brightness(new_brightness)
                        print(f"Brightness Decreased: {new_brightness}%")
                        last_action_time = time.time()
                    
                    
                    elif palm_center_x >= w / 2:
                        current_brightness = get_brightness()[0]
                        new_brightness = min(100, current_brightness + 5)
                        set_brightness(new_brightness)
                        print(f"Brightness Increased: {new_brightness}%")
                        last_action_time = time.time()

                          
            elif len(hands_fingers) == 2:
                fingers1 = hands_fingers[0]
                fingers2 = hands_fingers[1]
                
                
                if (fingers1 == [0, 1,  0, 0, 0] and fingers2 == [0, 0, 0, 0, 0]) or \
                   (fingers2 == [0, 1, 0, 0, 0] and fingers1 == [0, 0, 0, 0, 0]):
                    if time.time() - last_action_time > 0.5:
                        pyautogui.click()
                        print("Mouse Clicked!")
                        last_action_time = time.time() 
                
                
                if fingers1 == [0, 0, 0, 0, 0] and fingers2 == [0, 0, 0, 0, 0]:
                    if time.time() - last_action_time > 1:
                        print("Two Open Hands - Closing Script")
                        last_action_time = time.time()
                        break

    
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime

    cv2.putText(img, f'FPS: {int(fps)}', (30, 144),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Gesture Control System", img)
  
    key = cv2.waitKey(1) & 0xFF
    if key == 27 or key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()