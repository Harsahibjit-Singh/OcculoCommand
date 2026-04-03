# import cv2
# import mediapipe as mp
# import pyautogui
# import speech_recognition as sr
# import threading
# import time

# # Initialize
# recognizer = sr.Recognizer()
# cursor_active = False

# # Smooth movement
# prev_x, prev_y = 0, 0
# smooth_factor = 0.2


# # Voice control function
# def listen_for_commands():
#     global cursor_active

#     try:
#         with sr.Microphone() as source:
#             recognizer.adjust_for_ambient_noise(source)

#             while True:
#                 print("Listening...")
#                 try:
#                     audio = recognizer.listen(source, timeout=5)
#                     command = recognizer.recognize_google(audio).lower()
#                     print("Command:", command)

#                     if "off" in command:
#                         cursor_active = False
#                         print("Cursor OFF")

#                     elif "on" in command:
#                         cursor_active = True
#                         print("Cursor ON")

#                 except sr.WaitTimeoutError:
#                     continue
#                 except sr.UnknownValueError:
#                     print("Didn't catch that")
#                 except Exception as e:
#                     print("Speech error:", e)

#     except Exception as e:
#         print("Microphone error:", e)


# # Start voice thread
# threading.Thread(target=listen_for_commands, daemon=True).start()

# # Camera + FaceMesh
# cam = cv2.VideoCapture(0)
# face_mesh = mp.solutions.face_mesh.FaceMesh(refine_landmarks=True)

# screen_w, screen_h = pyautogui.size()

# while True:
#     success, frame = cam.read()
#     if not success:
#         continue

#     frame = cv2.flip(frame, 1)
#     rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

#     output = face_mesh.process(rgb_frame)

#     if output.multi_face_landmarks:
#         landmarks = output.multi_face_landmarks[0].landmark
#         frame_h, frame_w, _ = frame.shape

#         # 🔹 Cursor movement (NOSE - stable)
#         if cursor_active:
#             nose = landmarks[1]

#             x = int(nose.x * frame_w)
#             y = int(nose.y * frame_h)

#             cv2.circle(frame, (x, y), 5, (0, 255, 0))

#             screen_x = nose.x * screen_w
#             screen_y = nose.y * screen_h

#             # Smooth movement
#             curr_x = prev_x + (screen_x - prev_x) * smooth_factor
#             curr_y = prev_y + (screen_y - prev_y) * smooth_factor

#             pyautogui.moveTo(curr_x, curr_y)

#             prev_x, prev_y = curr_x, curr_y

#         # 🔹 Blink detection (LEFT EYE)
#         left_top = landmarks[159]
#         left_bottom = landmarks[145]

#         x1 = int(left_top.x * frame_w)
#         y1 = int(left_top.y * frame_h)
#         x2 = int(left_bottom.x * frame_w)
#         y2 = int(left_bottom.y * frame_h)

#         cv2.circle(frame, (x1, y1), 3, (0, 255, 255))
#         cv2.circle(frame, (x2, y2), 3, (0, 255, 255))

#         blink_distance = abs(left_top.y - left_bottom.y)

#         if cursor_active and blink_distance < 0.008:
#             pyautogui.click()
#             print("CLICK")
#             time.sleep(0.5)

#     # Display
#     cv2.imshow("Eye Controlled Mouse", frame)

#     if cv2.waitKey(1) & 0xFF == ord("q"):
#         break

# cam.release()
# cv2.destroyAllWindows()










# import cv2
# import mediapipe as mp
# import pyautogui
# import speech_recognition as sr
# import threading
# import time

# # --- Configuration & State ---
# pyautogui.FAILSAFE = True
# pyautogui.PAUSE = 0  # Reduces lag in mouse movements

# recognizer = sr.Recognizer()
# cursor_active = False
# is_dragging = False
# scroll_mode = False

# # Timing for Clicks & Drags
# last_left_blink_time = 0
# left_eye_closed_start = 0
# double_click_threshold = 0.4  # Seconds
# long_press_threshold = 0.8   # Seconds to trigger Drag

# # Smoothing
# prev_x, prev_y = 0, 0
# smooth_factor = 0.2

# # Thresholds (Adjust these based on your distance from camera)
# BLINK_THRESH = 0.008
# MOUTH_THRESH = 0.03

# # Initialize Mediapipe
# cam = cv2.VideoCapture(0)
# face_mesh = mp.solutions.face_mesh.FaceMesh(refine_landmarks=True)
# screen_w, screen_h = pyautogui.size()

# def listen_for_commands():
#     global cursor_active
#     try:
#         with sr.Microphone() as source:
#             recognizer.adjust_for_ambient_noise(source)
#             while True:
#                 try:
#                     audio = recognizer.listen(source, timeout=5)
#                     command = recognizer.recognize_google(audio).lower()
#                     if "off" in command:
#                         cursor_active = False
#                     elif "on" in command:
#                         cursor_active = True
#                 except:
#                     continue
#     except Exception as e:
#         print("Mic error:", e)

# threading.Thread(target=listen_for_commands, daemon=True).start()

# while True:
#     success, frame = cam.read()
#     if not success:
#         continue

#     frame = cv2.flip(frame, 1)
#     frame_h, frame_w, _ = frame.shape
#     rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#     output = face_mesh.process(rgb_frame)

#     if output.multi_face_landmarks:
#         landmarks = output.multi_face_landmarks[0].landmark
        
#         # 1. NOSE TRACKING (For Movement)
#         nose = landmarks[1]
#         screen_x = nose.x * screen_w
#         screen_y = nose.y * screen_h
#         curr_x = prev_x + (screen_x - prev_x) * smooth_factor
#         curr_y = prev_y + (screen_y - prev_y) * smooth_factor

#         # 2. MOUTH DETECTION (For Scrolling)
#         mouth_top = landmarks[13]
#         mouth_bottom = landmarks[14]
#         mouth_dist = abs(mouth_top.y - mouth_bottom.y)

#         if mouth_dist > MOUTH_THRESH:
#             scroll_mode = True
#             # Scroll based on vertical nose movement
#             diff_y = (curr_y - prev_y) * -5 
#             pyautogui.scroll(int(diff_y))
#         else:
#             scroll_mode = False
#             if cursor_active:
#                 pyautogui.moveTo(curr_x, curr_y)

#         prev_x, prev_y = curr_x, curr_y

#         # 3. EYE DETECTION (Left: Click/Drag | Right: Right Click)
#         left_top, left_bottom = landmarks[159], landmarks[145]
#         right_top, right_bottom = landmarks[386], landmarks[374]
        
#         left_blink = abs(left_top.y - left_bottom.y)
#         right_blink = abs(right_top.y - right_bottom.y)

#         # --- LEFT EYE LOGIC (Click, Double Click, Drag) ---
#         if cursor_active and left_blink < BLINK_THRESH:
#             if left_eye_closed_start == 0:
#                 left_eye_closed_start = time.time()
            
#             # Check for Long Press (Drag)
#             if not is_dragging and (time.time() - left_eye_closed_start) > long_press_threshold:
#                 pyautogui.mouseDown()
#                 is_dragging = True
#                 print("DRAG START")
        
#         elif left_eye_closed_start != 0: # Eye just opened
#             duration = time.time() - left_eye_closed_start
            
#             if is_dragging:
#                 # If we were dragging, opening the eye and blinking again drops it
#                 if duration < 0.3: # Quick blink to drop
#                     pyautogui.mouseUp()
#                     is_dragging = False
#                     print("DRAG END")
#             else:
#                 # Normal Click / Double Click logic
#                 current_time = time.time()
#                 if (current_time - last_left_blink_time) < double_click_threshold:
#                     pyautogui.doubleClick()
#                     print("DOUBLE CLICK")
#                 else:
#                     pyautogui.click()
#                     print("LEFT CLICK")
#                 last_left_blink_time = current_time
            
#             left_eye_closed_start = 0

#         # --- RIGHT EYE LOGIC (Right Click) ---
#         if cursor_active and right_blink < BLINK_THRESH:
#             pyautogui.rightClick()
#             print("RIGHT CLICK")
#             time.sleep(0.4) # Prevent multiple right clicks

#         # --- ON-SCREEN DISPLAY (HUD) ---
#         status = "INACTIVE (Say 'On')"
#         color = (0, 0, 255)
#         if cursor_active:
#             status = "ACTIVE"
#             color = (0, 255, 0)
#             if is_dragging: status = "DRAGGING"; color = (255, 0, 0)
#             if scroll_mode: status = "SCROLL MODE"; color = (255, 255, 0)

#         cv2.putText(frame, f"STATUS: {status}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
#         cv2.circle(frame, (int(nose.x * frame_w), int(nose.y * frame_h)), 5, color, -1)

#     cv2.imshow("OCCULO - Advanced Control", frame)
#     if cv2.waitKey(1) & 0xFF == ord("q"):
#         break

# cam.release()
# cv2.destroyAllWindows()


import cv2
import mediapipe as mp
import pyautogui
import speech_recognition as sr
import threading
import time
import os
import warnings

# ------------------ SETUP ------------------
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
warnings.filterwarnings("ignore", category=UserWarning)

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

print("\n🚀 OCCULO SYSTEM STARTING...")
print("🎤 Initializing microphone...")
print("📷 Initializing camera...\n")

# ------------------ STATE ------------------
recognizer = sr.Recognizer()
cursor_active = False
is_dragging = False
scroll_mode = False

last_left_blink_time = 0
left_eye_closed_start = 0

double_click_threshold = 0.4
long_press_threshold = 0.8

prev_x, prev_y = 0, 0
smooth_factor = 0.2

BLINK_THRESH = 0.008
MOUTH_THRESH = 0.03

# ------------------ CAMERA ------------------
cam = cv2.VideoCapture(0)
if not cam.isOpened():
    print("❌ ERROR: Camera not detected!")
    exit()

# ------------------ MEDIAPIPE ------------------
try:
    mp_face = mp.solutions.face_mesh
    face_mesh = mp_face.FaceMesh(refine_landmarks=True)
    print("✅ Mediapipe loaded successfully")
except Exception as e:
    print("❌ Mediapipe error:", e)
    exit()

screen_w, screen_h = pyautogui.size()
print(f"🖥 Screen Size: {screen_w} x {screen_h}")
print("🎤 Listening for voice commands: 'ON' / 'OFF'\n")

# ------------------ MIC THREAD ------------------
def listen_for_commands():
    global cursor_active
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source)
            print("🎤 Microphone ready. Say 'ON' or 'OFF'...\n")

            while True:
                try:
                    print("🎧 Listening...")
                    audio = recognizer.listen(source, timeout=5)

                    command = recognizer.recognize_google(audio).lower()
                    print(f"🗣 Heard: {command}")

                    if "off" in command:
                        cursor_active = False
                        print("🔴 Cursor DEACTIVATED")

                    elif "on" in command:
                        cursor_active = True
                        print("🟢 Cursor ACTIVATED")

                except sr.WaitTimeoutError:
                    print("⌛ No speech detected...")
                except sr.UnknownValueError:
                    print("🤷 Could not understand audio")
                except Exception as e:
                    print("⚠ Mic error:", e)

    except Exception as e:
        print("❌ Microphone setup failed:", e)

threading.Thread(target=listen_for_commands, daemon=True).start()

# ------------------ MAIN LOOP ------------------
print("🎥 Starting camera feed...\n")

while True:
    success, frame = cam.read()
    if not success:
        print("⚠ Frame not captured")
        continue

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    try:
        output = face_mesh.process(rgb_frame)
    except Exception as e:
        print("⚠ Mediapipe processing error:", e)
        continue

    if output.multi_face_landmarks:
        landmarks = output.multi_face_landmarks[0].landmark

        # -------- NOSE TRACKING --------
        nose = landmarks[1]
        screen_x = nose.x * screen_w
        screen_y = nose.y * screen_h

        curr_x = prev_x + (screen_x - prev_x) * smooth_factor
        curr_y = prev_y + (screen_y - prev_y) * smooth_factor

        # -------- MOUTH (SCROLL) --------
        mouth_top, mouth_bottom = landmarks[13], landmarks[14]
        mouth_dist = abs(mouth_top.y - mouth_bottom.y)

        print(f"👄 Mouth Distance: {round(mouth_dist, 4)}")

        if mouth_dist > MOUTH_THRESH:
            scroll_mode = True
            diff_y = (curr_y - prev_y) * -5
            pyautogui.scroll(int(diff_y))
            print(f"🟡 SCROLLING: {int(diff_y)}")
        else:
            scroll_mode = False
            if cursor_active:
                pyautogui.moveTo(curr_x, curr_y)

        prev_x, prev_y = curr_x, curr_y

        # -------- EYE DETECTION --------
        left_top, left_bottom = landmarks[159], landmarks[145]
        right_top, right_bottom = landmarks[386], landmarks[374]

        left_dist = abs(left_top.y - left_bottom.y)
        right_dist = abs(right_top.y - right_bottom.y)

        print(f"👁 Left: {round(left_dist,5)} | Right: {round(right_dist,5)}")

        both_closed = left_dist < BLINK_THRESH and right_dist < BLINK_THRESH

        # -------- LEFT EYE --------
        if cursor_active and left_dist < BLINK_THRESH and not both_closed:
            if left_eye_closed_start == 0:
                left_eye_closed_start = time.time()
                print("👁 Left eye CLOSED")

            if not is_dragging and (time.time() - left_eye_closed_start) > long_press_threshold:
                pyautogui.mouseDown()
                is_dragging = True
                print("🟠 DRAG STARTED")

        elif left_eye_closed_start != 0:
            duration = time.time() - left_eye_closed_start
            print(f"👁 Left eye OPEN (duration {round(duration,2)}s)")

            if is_dragging:
                pyautogui.mouseUp()
                is_dragging = False
                print("🔵 DRAG ENDED")

            else:
                current_time = time.time()
                if (current_time - last_left_blink_time) < double_click_threshold:
                    pyautogui.doubleClick()
                    print("⚡ DOUBLE CLICK")
                else:
                    pyautogui.click()
                    print("🖱 SINGLE CLICK")

                last_left_blink_time = current_time

            left_eye_closed_start = 0

        # -------- RIGHT EYE --------
        if cursor_active and right_dist < BLINK_THRESH and not both_closed:
            pyautogui.rightClick()
            print("🖱 RIGHT CLICK")
            time.sleep(0.4)

        # -------- HUD --------
        status = "INACTIVE"
        color = (0, 0, 255)

        if cursor_active:
            status = "ACTIVE"
            color = (0, 255, 0)
            if is_dragging:
                status = "DRAGGING"
                color = (255, 0, 0)
            if scroll_mode:
                status = "SCROLLING"
                color = (255, 255, 0)

        if both_closed:
            status = "NATURAL BLINK"
            color = (255, 255, 255)

        cv2.putText(frame, f"MODE: {status}", (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    cv2.imshow("OCCULO - Debug Mode", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        print("\n🛑 Exiting OCCULO...")
        break

# ------------------ CLEANUP ------------------
cam.release()
cv2.destroyAllWindows()
print("✅ System closed cleanly")