import cv2
import mediapipe as mp
import pyautogui
import time
import os
import warnings

# ------------------ SETUP ------------------
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
warnings.filterwarnings("ignore", category=UserWarning)

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

print("🚀 OCCULO HACKATHON BUILD (ULTRA MINIMAL HUD)")
print("👁️ Close BOTH eyes for 1.2s to turn ON/OFF")

# ------------------ STATE ------------------
cursor_active = False
is_dragging = False
scroll_mode = False

# Click/Drag Timing
last_left_blink_time = 0
left_eye_closed_start = 0
double_click_threshold = 0.4
long_press_threshold = 0.8

# Loop-Proof Toggle State
both_eyes_closed_start = 0
toggle_locked = False      
eyes_open_since = 0        

# Action Flash (For Judges)
action_text = ""
action_time = 0

# Smoothing
prev_x, prev_y = 0, 0
smooth_factor = 0.2

BLINK_THRESH = 0.008
MOUTH_THRESH = 0.03

# ------------------ INIT ------------------
cam = cv2.VideoCapture(0)
mp_face = mp.solutions.face_mesh
face_mesh = mp_face.FaceMesh(refine_landmarks=True)
screen_w, screen_h = pyautogui.size()

def trigger_action(text):
    """Helper to flash text on screen for exactly 1 second"""
    global action_text, action_time
    action_text = text
    action_time = time.time()
    print(f"> {text}")

# ------------------ MAIN LOOP ------------------
while True:
    success, frame = cam.read()
    if not success:
        continue

    frame = cv2.flip(frame, 1)
    frame_h, frame_w, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    output = face_mesh.process(rgb_frame)

    if output.multi_face_landmarks:
        landmarks = output.multi_face_landmarks[0].landmark
        current_time = time.time()

        # -------- 1. EXTRACT LANDMARKS --------
        nose = landmarks[1]
        left_eye_top, left_eye_bot = landmarks[159], landmarks[145]
        right_eye_top, right_eye_bot = landmarks[386], landmarks[374]
        
        screen_x, screen_y = nose.x * screen_w, nose.y * screen_h
        curr_x = prev_x + (screen_x - prev_x) * smooth_factor
        curr_y = prev_y + (screen_y - prev_y) * smooth_factor

        # -------- 2. MOUTH (SCROLL) --------
        mouth_dist = abs(landmarks[13].y - landmarks[14].y)
        if mouth_dist > MOUTH_THRESH:
            if not scroll_mode: 
                trigger_action("🟡 SCROLLING")
            scroll_mode = True
            pyautogui.scroll(int((curr_y - prev_y) * -5))
        else:
            scroll_mode = False
            if cursor_active:
                pyautogui.moveTo(curr_x, curr_y)
        prev_x, prev_y = curr_x, curr_y

        # -------- 3. EYE DISTANCES --------
        left_dist = abs(left_eye_top.y - left_eye_bot.y)
        right_dist = abs(right_eye_top.y - right_eye_bot.y)
        both_closed = left_dist < BLINK_THRESH and right_dist < BLINK_THRESH

    
     # -------- 4. THE PROGRESS BAR TOGGLE --------
        if both_closed:
            # If we just toggled, we 'lock' until eyes open again
            if not toggle_locked:
                if both_eyes_closed_start == 0:
                    both_eyes_closed_start = current_time
                
                elapsed = current_time - both_eyes_closed_start
                
                # DRAW PROGRESS BAR
                progress = min(1.0, elapsed / 1.2)
                bar_w = 300
                cv2.rectangle(frame, (frame_w//2 - bar_w//2, frame_h//2 + 20), (frame_w//2 + bar_w//2, frame_h//2 + 40), (50, 50, 50), -1)
                cv2.rectangle(frame, (frame_w//2 - bar_w//2, frame_h//2 + 20), (frame_w//2 - bar_w//2 + int(bar_w * progress), frame_h//2 + 40), (0, 165, 255), -1)
                
                remaining = max(0, 1.2 - elapsed)
                cv2.putText(frame, f"TOGGLING SYSTEM: {remaining:.1f}s", (frame_w//2 - 120, frame_h//2 + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)

                if elapsed >= 1.2:
                    cursor_active = not cursor_active 
                    trigger_action(f"🟢 SYSTEM ON" if cursor_active else "🔴 SYSTEM OFF")
                    toggle_locked = True # Prevents re-triggering while eyes stay closed
                    both_eyes_closed_start = 0 
            else:
                # Feedback to user that they need to open eyes to "arm" the toggle again
                cv2.putText(frame, "RELEASE TO RESET", (frame_w//2 - 100, frame_h//2 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            eyes_open_since = 0 # Reset the "open eye" counter because eyes are currently closed
        else:
            # Eyes are open
            if eyes_open_since == 0:
                eyes_open_since = current_time
            
            # Require eyes to be open for a short burst (0.2s) to unlock the toggle
            if current_time - eyes_open_since > 0.2:
                toggle_locked = False
                both_eyes_closed_start = 0

        # -------- 5. MOUSE ACTIONS --------
        if cursor_active:
            if left_dist < BLINK_THRESH and not both_closed:
                if left_eye_closed_start == 0:
                    left_eye_closed_start = current_time

                if not is_dragging and (current_time - left_eye_closed_start) > long_press_threshold:
                    pyautogui.mouseDown()
                    is_dragging = True
                    trigger_action("📂 DRAG START")

            elif left_eye_closed_start != 0:
                if is_dragging:
                    pyautogui.mouseUp()
                    is_dragging = False
                    trigger_action("📂 DRAG DROP")
                else:
                    if (current_time - last_left_blink_time) < double_click_threshold:
                        pyautogui.doubleClick()
                        trigger_action("🖱️ DOUBLE CLICK")
                    else:
                        pyautogui.click()
                        trigger_action("🖱️ LEFT CLICK")
                    last_left_blink_time = current_time
                left_eye_closed_start = 0

            if right_dist < BLINK_THRESH and not both_closed:
                pyautogui.rightClick()
                trigger_action("🖱️ RIGHT CLICK")
                time.sleep(0.4)

        # -------- 6. CLEAN ACTION FLASH --------
        # Only draws text if an action happened in the last 1.2 seconds.
        # Fades away to leave the screen 100% clean.
        if current_time - action_time < 1.2:
            cv2.putText(frame, action_text, (frame_w//2 - 120, frame_h - 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3)

    cv2.imshow("OCCULO", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()


# working fine but the only issue is need to make full head movement