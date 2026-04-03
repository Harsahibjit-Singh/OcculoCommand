# import cv2
# import mediapipe as mp
# import pyautogui
# import time
# import os
# import warnings

# # ------------------ SETUP ------------------
# # Hide messy terminal warnings
# os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
# warnings.filterwarnings("ignore", category=UserWarning)

# pyautogui.FAILSAFE = True
# pyautogui.PAUSE = 0

# print("🚀 OCCULO STARTED")
# print("👁️ Close BOTH eyes for 3 seconds to turn ON/OFF\n")

# # ------------------ STATE ------------------
# cursor_active = False
# is_dragging = False
# scroll_mode = False

# # Click/Drag Timing
# last_left_blink_time = 0
# left_eye_closed_start = 0
# double_click_threshold = 0.4
# long_press_threshold = 0.8

# # Toggle Logic (3-Second Hold)
# both_eyes_closed_start = 0
# toggle_cooldown = False  # Prevents rapid ON/OFF looping if you hold too long

# # Smoothing
# prev_x, prev_y = 0, 0
# smooth_factor = 0.2

# BLINK_THRESH = 0.008
# MOUTH_THRESH = 0.03

# # ------------------ INIT ------------------
# cam = cv2.VideoCapture(0)
# mp_face = mp.solutions.face_mesh
# face_mesh = mp_face.FaceMesh(refine_landmarks=True)
# screen_w, screen_h = pyautogui.size()

# # ------------------ MAIN LOOP ------------------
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

#         # -------- 1. NOSE TRACKING (CURSOR) --------
#         nose = landmarks[1]
#         screen_x = nose.x * screen_w
#         screen_y = nose.y * screen_h

#         curr_x = prev_x + (screen_x - prev_x) * smooth_factor
#         curr_y = prev_y + (screen_y - prev_y) * smooth_factor

#         # -------- 2. MOUTH (SCROLL) --------
#         mouth_top, mouth_bottom = landmarks[13], landmarks[14]
#         mouth_dist = abs(mouth_top.y - mouth_bottom.y)

#         if mouth_dist > MOUTH_THRESH:
#             scroll_mode = True
#             diff_y = (curr_y - prev_y) * -5
#             pyautogui.scroll(int(diff_y))
#         else:
#             scroll_mode = False
#             if cursor_active:
#                 pyautogui.moveTo(curr_x, curr_y)

#         prev_x, prev_y = curr_x, curr_y

#         # -------- 3. EYE DISTANCES --------
#         left_top, left_bottom = landmarks[159], landmarks[145]
#         right_top, right_bottom = landmarks[386], landmarks[374]

#         left_dist = abs(left_top.y - left_bottom.y)
#         right_dist = abs(right_top.y - right_bottom.y)

#         both_closed = left_dist < BLINK_THRESH and right_dist < BLINK_THRESH

#         # -------- 4. SYSTEM TOGGLE (3-SECOND HOLD) --------
#         if both_closed:
#             if both_eyes_closed_start == 0:
#                 both_eyes_closed_start = time.time()
            
#             elapsed_time = time.time() - both_eyes_closed_start
            
#             # If held for 3 seconds AND we aren't currently waiting for eyes to open
#             if elapsed_time >= 1 and not toggle_cooldown:
#                 cursor_active = not cursor_active # Flip the state
#                 print(f"🔄 SYSTEM {'ON' if cursor_active else 'OFF'}")
#                 toggle_cooldown = True # Lock until eyes open
                
#             # Visual Timer Feedback on screen
#             if not toggle_cooldown:
#                 remaining = max(0, 3.0 - elapsed_time)
#                 cv2.putText(frame, f"Toggling in {remaining:.1f}s", (frame_w//2 - 100, frame_h//2), 
#                             cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 3)
#         else:
#             # Eyes are open, reset the timers and cooldowns
#             both_eyes_closed_start = 0
#             toggle_cooldown = False

#         # -------- 5. MOUSE ACTIONS (ONLY IF ACTIVE) --------
#         if cursor_active:
#             # LEFT CLICK / DRAG (Left Eye Wink)
#             if left_dist < BLINK_THRESH and not both_closed:
#                 if left_eye_closed_start == 0:
#                     left_eye_closed_start = time.time()

#                 if not is_dragging and (time.time() - left_eye_closed_start) > long_press_threshold:
#                     pyautogui.mouseDown()
#                     is_dragging = True
#                     print("📂 DRAG START")

#             elif left_eye_closed_start != 0:
#                 if is_dragging:
#                     pyautogui.mouseUp()
#                     is_dragging = False
#                     print("📂 DRAG END")
#                 else:
#                     current_time = time.time()
#                     if (current_time - last_left_blink_time) < double_click_threshold:
#                         pyautogui.doubleClick()
#                         print("🖱️ DOUBLE CLICK")
#                     else:
#                         pyautogui.click()
#                         print("🖱️ LEFT CLICK")
#                     last_left_blink_time = current_time
#                 left_eye_closed_start = 0

#             # RIGHT CLICK (Right Eye Wink)
#             if right_dist < BLINK_THRESH and not both_closed:
#                 pyautogui.rightClick()
#                 print("🖱️ RIGHT CLICK")
#                 time.sleep(0.4)

#         # -------- 6. HUD DISPLAY --------
#         status = "OFF (Close eyes 3s)"
#         color = (0, 0, 255)
        
#         if cursor_active:
#             status = "ACTIVE"
#             color = (0, 255, 0)
#             if is_dragging: status = "DRAGGING"; color = (255, 0, 0)
#             if scroll_mode: status = "SCROLLING"; color = (255, 255, 0)

#         # Draw Status text and Nose tracker
#         cv2.putText(frame, f"MODE: {status}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
#         if cursor_active:
#             cv2.circle(frame, (int(nose.x * frame_w), int(nose.y * frame_h)), 5, color, -1)

#     cv2.imshow("OCCULO", frame)

#     if cv2.waitKey(1) & 0xFF == ord("q"):
#         break

# cam.release()
# cv2.destroyAllWindows()






import cv2
import mediapipe as mp
import pyautogui
import time
import os
import logging
from logging.handlers import RotatingFileHandler
import warnings

# ------------------ 1. PRODUCTION LOGGING CONFIG ------------------
# Create a log directory if it doesn't exist
if not os.path.exists("logs"):
    os.makedirs("logs")

# Configure Logger
logger = logging.getLogger("OCCULO")
logger.setLevel(logging.DEBUG)

# Format: [2026-04-03 15:45:01] [INFO] [Module]: Message
formatter = logging.Formatter('[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s')

# Handler 1: Console (Show only INFO and above to keep it clean)
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

# Handler 2: File (Store everything including DEBUG, 5MB max, keep 3 backup files)
file_handler = RotatingFileHandler("logs/occulo.log", maxBytes=5*1024*1024, backupCount=3)
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)

logger.addHandler(console_handler)
logger.addHandler(file_handler)

# Silence external noise (TensorFlow, Mediapipe, etc.)
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
warnings.filterwarnings("ignore", category=UserWarning)
logging.getLogger('mediapipe').setLevel(logging.ERROR)

# ------------------ 2. APP STATE ------------------
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

class OcculoState:
    def __init__(self):
        self.cursor_active = False
        self.is_dragging = False
        self.scroll_mode = False
        
        # Timings
        self.last_left_blink = 0
        self.left_eye_closed_start = 0
        self.both_eyes_closed_start = 0
        self.eyes_open_since = time.time()
        
        # Protective Locks
        self.toggle_locked = False
        self.double_click_thresh = 0.4
        self.drag_thresh = 0.8
        self.toggle_hold_thresh = 1.2
        
        # Coordinates
        self.prev_x, self.prev_y = 0, 0
        self.smooth_factor = 0.2

state = OcculoState()
logger.info("Application initialized.")

# ------------------ 3. CORE LOGIC ------------------
BLINK_THRESH = 0.008
MOUTH_THRESH = 0.03

cam = cv2.VideoCapture(0)
if not cam.isOpened():
    logger.critical("Could not open camera. Exiting.")
    exit()

face_mesh = mp.solutions.face_mesh.FaceMesh(refine_landmarks=True)
screen_w, screen_h = pyautogui.size()

try:
    while True:
        success, frame = cam.read()
        if not success:
            logger.warning("Dropped frame from camera.")
            continue

        frame = cv2.flip(frame, 1)
        frame_h, frame_w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        output = face_mesh.process(rgb_frame)

        if output.multi_face_landmarks:
            landmarks = output.multi_face_landmarks[0].landmark
            now = time.time()

            # --- FEATURES ---
            nose = landmarks[1]
            left_dist = abs(landmarks[159].y - landmarks[145].y)
            right_dist = abs(landmarks[386].y - landmarks[374].y)
            mouth_dist = abs(landmarks[13].y - landmarks[14].y)
            both_closed = left_dist < BLINK_THRESH and right_dist < BLINK_THRESH

            # --- LOOP-PROOF TOGGLE ---
            if both_closed:
                if not state.toggle_locked:
                    if state.both_eyes_closed_start == 0:
                        state.both_eyes_closed_start = now
                    
                    if now - state.both_eyes_closed_start >= state.toggle_hold_thresh:
                        state.cursor_active = not state.cursor_active
                        logger.info(f"System Toggle: {'ENABLED' if state.cursor_active else 'DISABLED'}")
                        state.toggle_locked = True
                        state.both_eyes_closed_start = 0
                state.eyes_open_since = 0
            else:
                if state.eyes_open_since == 0: state.eyes_open_since = now
                if now - state.eyes_open_since > 0.5:
                    state.toggle_locked = False

            # --- MOUSE LOGIC ---
            if state.cursor_active:
                # Smoothing & Movement
                curr_x = state.prev_x + (nose.x * screen_w - state.prev_x) * state.smooth_factor
                curr_y = state.prev_y + (nose.y * screen_h - state.prev_y) * state.smooth_factor
                
                # Scroll
                if mouth_dist > MOUTH_THRESH:
                    state.scroll_mode = True
                    pyautogui.scroll(int((curr_y - state.prev_y) * -5))
                else:
                    state.scroll_mode = False
                    pyautogui.moveTo(curr_x, curr_y)
                
                state.prev_x, state.prev_y = curr_x, curr_y

                # Left Wink (Click/Drag)
                if left_dist < BLINK_THRESH and not both_closed:
                    if state.left_eye_closed_start == 0:
                        state.left_eye_closed_start = now
                    if not state.is_dragging and (now - state.left_eye_closed_start) > state.drag_thresh:
                        pyautogui.mouseDown()
                        state.is_dragging = True
                        logger.debug("Action: Dragging Start")
                
                elif state.left_eye_closed_start != 0:
                    if state.is_dragging:
                        pyautogui.mouseUp()
                        state.is_dragging = False
                        logger.debug("Action: Dragging End")
                    else:
                        if (now - state.last_left_blink) < state.double_click_thresh:
                            pyautogui.doubleClick()
                            logger.debug("Action: Double Click")
                        else:
                            pyautogui.click()
                            logger.debug("Action: Left Click")
                        state.last_left_blink = now
                    state.left_eye_closed_start = 0

                # Right Wink
                if right_dist < BLINK_THRESH and not both_closed:
                    pyautogui.rightClick()
                    logger.debug("Action: Right Click")
                    time.sleep(0.4)

            # --- HUD ---
            status_text = "ACTIVE" if state.cursor_active else "OFF"
            color = (0, 255, 0) if state.cursor_active else (0, 0, 255)
            cv2.putText(frame, f"MODE: {status_text}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            if state.toggle_locked and both_closed:
                cv2.putText(frame, "LOCKED - OPEN EYES", (frame_w//2-120, frame_h//2), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        cv2.imshow("OCCULO Production", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            logger.info("User requested exit via 'q'.")
            break

except Exception as e:
    logger.exception("A critical runtime error occurred:")

finally:
    cam.release()
    cv2.destroyAllWindows()
    logger.info("Shutdown complete.")