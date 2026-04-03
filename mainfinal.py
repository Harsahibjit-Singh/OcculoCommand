import cv2
import mediapipe as mp
import pyautogui
import time
import os
import warnings
import math
import speech_recognition as sr
import queue
import threading

# ------------------ SETUP ------------------
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
warnings.filterwarnings("ignore", category=UserWarning)

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

print("🚀 OCCULO COMMAND (SYSTEM LOGGING ACTIVE)")
print("👁️ CURSOR: Close BOTH eyes for 1.2s to turn ON/OFF")
print("🎙️ KEYBOARD: Say 'Keyboard on' to toggle typing")
print("⌨️ WORD DELETE: Say 'Delete' to remove the last word spoken")
print("-" * 50)

# ------------------ STATE ------------------
cursor_active = False
keyboard_active = False  
is_dragging = False
scroll_mode = False

last_left_blink_time = 0
left_eye_closed_start = 0
double_click_threshold = 0.4
long_press_threshold = 0.8
both_eyes_closed_start = 0
toggle_locked = False      
eyes_open_since = 0        

action_text = ""
action_time = 0

screen_w, screen_h = pyautogui.size()
prev_x, prev_y = screen_w // 2, screen_h // 2
anchor_x, anchor_y = 0.5, 0.5  

SENSITIVITY = 3.5  
MACRO_SMOOTH = 0.15 
MICRO_SMOOTH = 0.02 

BLINK_THRESH = 0.008
MOUTH_THRESH = 0.03

# ------------------ SPEECH-TO-TEXT SETUP ------------------
speech_queue = queue.Queue()
recognizer = sr.Recognizer()

def speech_callback(recognizer, audio):
    try:
        text = recognizer.recognize_google(audio)
        print(f"\n[SPEECH HEARD]: '{text}'") 
        speech_queue.put(text) 
    except sr.UnknownValueError:
        pass 
    except sr.RequestError as e:
        print(f"\n⚠️ Speech API Error: {e}")

def init_speech_engine():
    mic = sr.Microphone()
    with mic as source:
        print("🎤 Calibrating microphone... (2 seconds)")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        print("🎤 Microphone ready!")
    recognizer.listen_in_background(mic, speech_callback)

threading.Thread(target=init_speech_engine, daemon=True).start()

# ------------------ INIT ------------------
cam = cv2.VideoCapture(0)
mp_face = mp.solutions.face_mesh
face_mesh = mp_face.FaceMesh(refine_landmarks=True)

def trigger_action(text, x=None, y=None):
    """Centralized Logging and Visual Flash"""
    global action_text, action_time
    action_text = text
    action_time = time.time()
    
    timestamp = time.strftime('%H:%M:%S')
    coords = f" at ({int(x)}, {int(y)})" if x is not None else ""
    
    if "CURSOR" in text or "KEYBOARD" in text:
        print(f"[{timestamp}] 🛠️ SYSTEM: {text}")
    elif "CLICK" in text or "DRAG" in text:
        print(f"[{timestamp}] 🖱️ MOUSE: {text}{coords}")
    elif "SCROLL" in text:
        print(f"[{timestamp}] 📜 MOUSE: {text}")
    elif "TYPING" in text or "[" in text:
         print(f"[{timestamp}] ⌨️ KEYS: {text}")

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

        # -------- 1. POSITION MATH --------
        nose = landmarks[1]
        left_eye_top, left_eye_bot = landmarks[159], landmarks[145]
        right_eye_top, right_eye_bot = landmarks[386], landmarks[374]
        
        rel_x = (nose.x - anchor_x) * SENSITIVITY
        rel_y = (nose.y - anchor_y) * SENSITIVITY
        
        target_x = max(0, min(screen_w, screen_w * (0.5 + rel_x)))
        target_y = max(0, min(screen_h, screen_h * (0.5 + rel_y)))

        dist = math.hypot(target_x - prev_x, target_y - prev_y)
        current_smooth = MICRO_SMOOTH if dist < 40 else MACRO_SMOOTH
        curr_x = prev_x + (target_x - prev_x) * current_smooth
        curr_y = prev_y + (target_y - prev_y) * current_smooth

        # -------- 2. MOUTH (SCROLL) --------
        mouth_dist = abs(landmarks[13].y - landmarks[14].y)
        if mouth_dist > MOUTH_THRESH:
            if not scroll_mode: 
                trigger_action("🟡 SCROLLING START")
            scroll_mode = True
            pyautogui.scroll(int((curr_y - prev_y) * -5))
        else:
            if scroll_mode:
                trigger_action("⚪ SCROLLING STOP")
            scroll_mode = False
            if cursor_active:
                pyautogui.moveTo(curr_x, curr_y)
        prev_x, prev_y = curr_x, curr_y

        # -------- 3. EYE DISTANCES --------
        left_dist = abs(left_eye_top.y - left_eye_bot.y)
        right_dist = abs(right_eye_top.y - right_eye_bot.y)
        both_closed = left_dist < BLINK_THRESH and right_dist < BLINK_THRESH

        # -------- 4. CURSOR TOGGLE --------
        if both_closed:
            if not toggle_locked:
                if both_eyes_closed_start == 0: both_eyes_closed_start = current_time
                elapsed = current_time - both_eyes_closed_start
                progress = min(1.0, elapsed / 1.2)
                
                # Visual Bar
                bar_w = 300
                cv2.rectangle(frame, (frame_w//2 - bar_w//2, frame_h//2 + 20), (frame_w//2 + bar_w//2, frame_h//2 + 40), (50, 50, 50), -1)
                cv2.rectangle(frame, (frame_w//2 - bar_w//2, frame_h//2 + 20), (frame_w//2 - bar_w//2 + int(bar_w * progress), frame_h//2 + 40), (0, 165, 255), -1)

                if elapsed >= 1.2:
                    cursor_active = not cursor_active 
                    trigger_action(f"🟢 CURSOR {'ON' if cursor_active else 'OFF'}")
                    toggle_locked = True
                    both_eyes_closed_start = 0 
                    if cursor_active:
                        anchor_x, anchor_y = nose.x, nose.y
                        prev_x, prev_y = screen_w // 2, screen_h // 2
            eyes_open_since = 0 
        else:
            if eyes_open_since == 0: eyes_open_since = current_time
            if current_time - eyes_open_since > 0.2:
                toggle_locked = False
                both_eyes_closed_start = 0

        # -------- 5. MOUSE ACTIONS --------
        if cursor_active:
            if left_dist < BLINK_THRESH and not both_closed:
                if left_eye_closed_start == 0: left_eye_closed_start = current_time
                if not is_dragging and (current_time - left_eye_closed_start) > long_press_threshold:
                    pyautogui.mouseDown()
                    is_dragging = True
                    trigger_action("📂 DRAG START", curr_x, curr_y)

            elif left_eye_closed_start != 0:
                if is_dragging:
                    pyautogui.mouseUp()
                    is_dragging = False
                    trigger_action("📂 DRAG DROP", curr_x, curr_y)
                else:
                    if (current_time - last_left_blink_time) < double_click_threshold:
                        pyautogui.doubleClick()
                        trigger_action("🖱️ DOUBLE CLICK", curr_x, curr_y)
                    else:
                        pyautogui.click()
                        trigger_action("🖱️ LEFT CLICK", curr_x, curr_y)
                    last_left_blink_time = current_time
                left_eye_closed_start = 0

            if right_dist < BLINK_THRESH and not both_closed:
                pyautogui.rightClick()
                trigger_action("🖱️ RIGHT CLICK", curr_x, curr_y)
                time.sleep(0.4)

    # -------- 6. UI OVERLAY --------
    if current_time - action_time < 1.2:
        cv2.putText(frame, action_text, (frame_w//2 - 120, frame_h - 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3)
    
    cv2.putText(frame, f"CURSOR: {'ON' if cursor_active else 'OFF'}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0) if cursor_active else (0, 0, 255), 2)
    cv2.putText(frame, f"KEYBOARD: {'ON' if keyboard_active else 'OFF'}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0) if keyboard_active else (0, 0, 255), 2)

    # -------- 7. SPEECH COMMANDS & LOGS --------
    while not speech_queue.empty():
        raw_text = speech_queue.get()
        command_text = raw_text.strip().lower().replace(".", "").replace("!", "").replace("?", "")

        if command_text in ["keyboard on", "turn on keyboard"]:
            keyboard_active = True
            trigger_action("🎙️ KEYBOARD ON")
            continue
        elif command_text in ["keyboard of", "keyboard off", "turn off keyboard"]:
            keyboard_active = False
            trigger_action("🔇 KEYBOARD OFF")
            continue

        if not keyboard_active:
            print(f"   [LOG] Ignored: '{raw_text}' (Keyboard is OFF)")
            continue

        # --- DIFFERENTIATED DELETE VS BACKSPACE ---
        if command_text == "delete":
            # Deletes the whole word to the left
            pyautogui.hotkey('ctrl', 'backspace')
            trigger_action("⌨️ [DELETE WORD]")
        elif command_text == "backspace":
            # Deletes a single character
            pyautogui.press('backspace')
            trigger_action("⌨️ [BACKSPACE]")
        
        # --- OTHER COMMANDS ---
        elif command_text in ["enter", "new line"]:
            pyautogui.press('enter')
            trigger_action("⌨️ [ENTER]")
        elif command_text in ["space", "spacebar"]:
            pyautogui.press('space')
            trigger_action("⌨️ [SPACE]")
        elif command_text == "select all":
            pyautogui.hotkey('ctrl', 'a')
            trigger_action("⌨️ [SELECT ALL]")
        elif command_text == "copy":
            pyautogui.hotkey('ctrl', 'c')
            trigger_action("⌨️ [COPY]")
        elif command_text == "paste":
            pyautogui.hotkey('ctrl', 'v')
            trigger_action("⌨️ [PASTE]")
        elif command_text == "undo":
            pyautogui.hotkey('ctrl', 'z')
            trigger_action("⌨️ [UNDO]")
        else:
            pyautogui.write(raw_text + " ", interval=0.01)
            trigger_action(f"⌨️ TYPED: '{raw_text}'")

    cv2.imshow("OCCULO", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()