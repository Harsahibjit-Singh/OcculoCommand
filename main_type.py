# import cv2
# import mediapipe as mp
# import pyautogui
# import time
# import os
# import warnings
# import math
# import speech_recognition as sr
# import queue
# import threading

# # ------------------ SETUP ------------------
# os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
# warnings.filterwarnings("ignore", category=UserWarning)

# pyautogui.FAILSAFE = True
# pyautogui.PAUSE = 0

# print("🚀 OCCULO HACKATHON BUILD (INDEPENDENT CURSOR & SPEECH)")
# print("👁️ CURSOR: Close BOTH eyes for 1.2s to turn ON/OFF")
# print("🎙️ KEYBOARD: Say 'Keyboard on' or 'Keyboard off' to toggle typing")

# # ------------------ STATE ------------------
# cursor_active = False
# keyboard_active = False  # <-- NEW: Keyboard starts OFF for safety
# is_dragging = False
# scroll_mode = False

# # Click/Drag Timing
# last_left_blink_time = 0
# left_eye_closed_start = 0
# double_click_threshold = 0.4
# long_press_threshold = 0.8

# # Loop-Proof Toggle State
# both_eyes_closed_start = 0
# toggle_locked = False      
# eyes_open_since = 0        

# # Action Flash (For Judges)
# action_text = ""
# action_time = 0

# # --- SENSITIVITY & SMOOTHING ---
# screen_w, screen_h = pyautogui.size()
# prev_x, prev_y = screen_w // 2, screen_h // 2
# anchor_x, anchor_y = 0.5, 0.5  

# SENSITIVITY = 3.5  
# MACRO_SMOOTH = 0.15 
# MICRO_SMOOTH = 0.02 

# BLINK_THRESH = 0.008
# MOUTH_THRESH = 0.03

# # ------------------ SPEECH-TO-TEXT SETUP ------------------
# speech_queue = queue.Queue()
# recognizer = sr.Recognizer()

# def speech_callback(recognizer, audio):
#     """Runs in the background. Pushes raw text to queue."""
#     try:
#         text = recognizer.recognize_google(audio)
#         print(f"\n🗣️ HEARD: '{text}'\n> ", end="") 
#         speech_queue.put(text) # Pass the exact text to the main loop
#     except sr.UnknownValueError:
#         pass 
#     except sr.RequestError as e:
#         print(f"\n⚠️ Speech API Error: {e}")

# def init_speech_engine():
#     mic = sr.Microphone()
#     with mic as source:
#         print("🎤 Calibrating microphone for background noise... (2 seconds)")
#         recognizer.adjust_for_ambient_noise(source, duration=2)
#         print("🎤 Microphone ready! Say 'Keyboard on' to start typing.")
    
#     recognizer.listen_in_background(mic, speech_callback)

# # Start speech engine
# threading.Thread(target=init_speech_engine, daemon=True).start()

# # ------------------ INIT ------------------
# cam = cv2.VideoCapture(0)
# mp_face = mp.solutions.face_mesh
# face_mesh = mp_face.FaceMesh(refine_landmarks=True)

# def trigger_action(text):
#     """Helper to flash text on screen for exactly 1 second"""
#     global action_text, action_time
#     action_text = text
#     action_time = time.time()
#     print(f"> {text}")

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
#         current_time = time.time()

#         # -------- 1. EXTRACT LANDMARKS & CALC POSITION --------
#         nose = landmarks[1]
#         left_eye_top, left_eye_bot = landmarks[159], landmarks[145]
#         right_eye_top, right_eye_bot = landmarks[386], landmarks[374]
        
#         rel_x = (nose.x - anchor_x) * SENSITIVITY
#         rel_y = (nose.y - anchor_y) * SENSITIVITY
        
#         target_x = max(0, min(screen_w, screen_w * (0.5 + rel_x)))
#         target_y = max(0, min(screen_h, screen_h * (0.5 + rel_y)))

#         dist = math.hypot(target_x - prev_x, target_y - prev_y)
#         current_smooth = MICRO_SMOOTH if dist < 40 else MACRO_SMOOTH

#         curr_x = prev_x + (target_x - prev_x) * current_smooth
#         curr_y = prev_y + (target_y - prev_y) * current_smooth

#         # -------- 2. MOUTH (SCROLL) --------
#         mouth_dist = abs(landmarks[13].y - landmarks[14].y)
#         if mouth_dist > MOUTH_THRESH:
#             if not scroll_mode: 
#                 trigger_action("🟡 SCROLLING")
#             scroll_mode = True
#             pyautogui.scroll(int((curr_y - prev_y) * -5))
#         else:
#             scroll_mode = False
#             if cursor_active:
#                 pyautogui.moveTo(curr_x, curr_y)
#         prev_x, prev_y = curr_x, curr_y

#         # -------- 3. EYE DISTANCES --------
#         left_dist = abs(left_eye_top.y - left_eye_bot.y)
#         right_dist = abs(right_eye_top.y - right_eye_bot.y)
#         both_closed = left_dist < BLINK_THRESH and right_dist < BLINK_THRESH

#         # -------- 4. CURSOR TOGGLE (EYES ONLY) --------
#         if both_closed:
#             if not toggle_locked:
#                 if both_eyes_closed_start == 0:
#                     both_eyes_closed_start = current_time
                
#                 elapsed = current_time - both_eyes_closed_start
#                 progress = min(1.0, elapsed / 1.2)
#                 bar_w = 300
#                 cv2.rectangle(frame, (frame_w//2 - bar_w//2, frame_h//2 + 20), (frame_w//2 + bar_w//2, frame_h//2 + 40), (50, 50, 50), -1)
#                 cv2.rectangle(frame, (frame_w//2 - bar_w//2, frame_h//2 + 20), (frame_w//2 - bar_w//2 + int(bar_w * progress), frame_h//2 + 40), (0, 165, 255), -1)
                
#                 remaining = max(0, 1.2 - elapsed)
#                 cv2.putText(frame, f"CURSOR TOGGLE: {remaining:.1f}s", (frame_w//2 - 120, frame_h//2 + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)

#                 if elapsed >= 1.2:
#                     cursor_active = not cursor_active 
#                     trigger_action(f"🟢 CURSOR ON" if cursor_active else "🔴 CURSOR OFF")
#                     toggle_locked = True
#                     both_eyes_closed_start = 0 
                    
#                     if cursor_active:
#                         anchor_x, anchor_y = nose.x, nose.y
#                         prev_x, prev_y = screen_w // 2, screen_h // 2
#             else:
#                 cv2.putText(frame, "RELEASE TO RESET", (frame_w//2 - 100, frame_h//2 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
#             eyes_open_since = 0 
#         else:
#             if eyes_open_since == 0:
#                 eyes_open_since = current_time
#             if current_time - eyes_open_since > 0.2:
#                 toggle_locked = False
#                 both_eyes_closed_start = 0

#         # -------- 5. MOUSE ACTIONS --------
#         if cursor_active:
#             if left_dist < BLINK_THRESH and not both_closed:
#                 if left_eye_closed_start == 0:
#                     left_eye_closed_start = current_time

#                 if not is_dragging and (current_time - left_eye_closed_start) > long_press_threshold:
#                     pyautogui.mouseDown()
#                     is_dragging = True
#                     trigger_action("📂 DRAG START")

#             elif left_eye_closed_start != 0:
#                 if is_dragging:
#                     pyautogui.mouseUp()
#                     is_dragging = False
#                     trigger_action("📂 DRAG DROP")
#                 else:
#                     if (current_time - last_left_blink_time) < double_click_threshold:
#                         pyautogui.doubleClick()
#                         trigger_action("🖱️ DOUBLE CLICK")
#                     else:
#                         pyautogui.click()
#                         trigger_action("🖱️ LEFT CLICK")
#                     last_left_blink_time = current_time
#                 left_eye_closed_start = 0

#             if right_dist < BLINK_THRESH and not both_closed:
#                 pyautogui.rightClick()
#                 trigger_action("🖱️ RIGHT CLICK")
#                 time.sleep(0.4)

#     # -------- 6. CLEAN ACTION FLASH --------
#     if current_time - action_time < 1.2:
#         cv2.putText(frame, action_text, (frame_w//2 - 120, frame_h - 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3)
    
#     # Show active states in the top corner for the user
#     cv2.putText(frame, f"CURSOR: {'ON' if cursor_active else 'OFF'}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0) if cursor_active else (0, 0, 255), 2)
#     cv2.putText(frame, f"KEYBOARD: {'ON' if keyboard_active else 'OFF'}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0) if keyboard_active else (0, 0, 255), 2)

#     # -------- 7. PROCESS SPEECH QUEUE & COMMANDS --------
#     while not speech_queue.empty():
#         raw_text = speech_queue.get()
#         # Clean the text to make commands match reliably (lowercase, remove punctuation)
#         command_text = raw_text.strip().lower().replace(".", "").replace("!", "").replace("?", "")

#         # A. ALWAYS ACTIVE: Toggle Commands
#         if command_text in ["keyboard on", "turn on keyboard", "start keyboard"]:
#             keyboard_active = True
#             trigger_action("🎙️ KEYBOARD ON")
#             continue
#         elif command_text in ["keyboard off", "turn off keyboard", "stop keyboard"]:
#             keyboard_active = False
#             trigger_action("🔇 KEYBOARD OFF")
#             continue

#         # B. If Keyboard is OFF, ignore all other speech
#         if not keyboard_active:
#             continue

#         # C. KEYBOARD ON: Action Commands
#         if command_text in ["delete", "backspace"]:
#             pyautogui.press('backspace')
#             trigger_action("⌨️ [BACKSPACE]")
#         elif command_text in ["enter", "new line"]:
#             pyautogui.press('enter')
#             trigger_action("⌨️ [ENTER]")
#         elif command_text in ["space", "spacebar"]:
#             pyautogui.press('space')
#             trigger_action("⌨️ [SPACE]")
#         elif command_text == "select all":
#             pyautogui.hotkey('ctrl', 'a')
#             trigger_action("⌨️ [SELECT ALL]")
#         elif command_text == "copy":
#             pyautogui.hotkey('ctrl', 'c')
#             trigger_action("⌨️ [COPY]")
#         elif command_text == "paste":
#             pyautogui.hotkey('ctrl', 'v')
#             trigger_action("⌨️ [PASTE]")
#         elif command_text == "undo":
#             pyautogui.hotkey('ctrl', 'z')
#             trigger_action("⌨️ [UNDO]")
#         else:
#             # D. Standard Typing (Adds a space after the word automatically)
#             pyautogui.write(raw_text + " ", interval=0.01)
#             trigger_action("⌨️ TYPING...")

#     cv2.imshow("OCCULO", frame)
#     if cv2.waitKey(1) & 0xFF == ord("q"):
#         break

# cam.release()
# cv2.destroyAllWindows()







# with speech recognition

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

print("🚀 OCCULO HACKATHON BUILD (INDEPENDENT CURSOR & SPEECH)")
print("👁️ CURSOR: Close BOTH eyes for 1.2s to turn ON/OFF")
print("🎙️ KEYBOARD: Say 'Keyboard on' or 'Keyboard off' to toggle typing")
print("📝 LOGS: Verbose speech logging is ACTIVE.\n")

# ------------------ STATE ------------------
cursor_active = False
keyboard_active = False  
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

# --- SENSITIVITY & SMOOTHING ---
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
    """Runs in the background. Pushes raw text to queue."""
    try:
        text = recognizer.recognize_google(audio)
        # We catch it here first just to confirm the microphone works
        print(f"\n[MIC HEARD]: '{text}'") 
        speech_queue.put(text) 
    except sr.UnknownValueError:
        pass # Unrecognized ambient noise
    except sr.RequestError as e:
        print(f"\n⚠️ Speech API Error: {e}")

def init_speech_engine():
    mic = sr.Microphone()
    with mic as source:
        print("🎤 Calibrating microphone for background noise... (2 seconds)")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        print("🎤 Microphone ready! Say 'Keyboard on' to start typing.")
    
    recognizer.listen_in_background(mic, speech_callback)

# Start speech engine
threading.Thread(target=init_speech_engine, daemon=True).start()

# ------------------ INIT ------------------
cam = cv2.VideoCapture(0)
mp_face = mp.solutions.face_mesh
face_mesh = mp_face.FaceMesh(refine_landmarks=True)

def trigger_action(text):
    """Helper to flash text on screen for exactly 1 second"""
    global action_text, action_time
    action_text = text
    action_time = time.time()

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

        # -------- 1. EXTRACT LANDMARKS & CALC POSITION --------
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

        # -------- 4. CURSOR TOGGLE (EYES ONLY) --------
        if both_closed:
            if not toggle_locked:
                if both_eyes_closed_start == 0:
                    both_eyes_closed_start = current_time
                
                elapsed = current_time - both_eyes_closed_start
                progress = min(1.0, elapsed / 1.2)
                bar_w = 300
                cv2.rectangle(frame, (frame_w//2 - bar_w//2, frame_h//2 + 20), (frame_w//2 + bar_w//2, frame_h//2 + 40), (50, 50, 50), -1)
                cv2.rectangle(frame, (frame_w//2 - bar_w//2, frame_h//2 + 20), (frame_w//2 - bar_w//2 + int(bar_w * progress), frame_h//2 + 40), (0, 165, 255), -1)
                
                remaining = max(0, 1.2 - elapsed)
                cv2.putText(frame, f"CURSOR TOGGLE: {remaining:.1f}s", (frame_w//2 - 120, frame_h//2 + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)

                if elapsed >= 1.2:
                    cursor_active = not cursor_active 
                    trigger_action(f"🟢 CURSOR ON" if cursor_active else "🔴 CURSOR OFF")
                    toggle_locked = True
                    both_eyes_closed_start = 0 
                    
                    if cursor_active:
                        anchor_x, anchor_y = nose.x, nose.y
                        prev_x, prev_y = screen_w // 2, screen_h // 2
            else:
                cv2.putText(frame, "RELEASE TO RESET", (frame_w//2 - 100, frame_h//2 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            eyes_open_since = 0 
        else:
            if eyes_open_since == 0:
                eyes_open_since = current_time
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
    if current_time - action_time < 1.2:
        cv2.putText(frame, action_text, (frame_w//2 - 120, frame_h - 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3)
    
    cv2.putText(frame, f"CURSOR: {'ON' if cursor_active else 'OFF'}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0) if cursor_active else (0, 0, 255), 2)
    cv2.putText(frame, f"KEYBOARD: {'ON' if keyboard_active else 'OFF'}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0) if keyboard_active else (0, 0, 255), 2)

    # -------- 7. PROCESS SPEECH QUEUE & COMMANDS --------
    while not speech_queue.empty():
        raw_text = speech_queue.get()
        command_text = raw_text.strip().lower().replace(".", "").replace("!", "").replace("?", "")

        print(f"-> Evaluating: '{raw_text}'") # Show what the system is currently looking at

        # A. ALWAYS ACTIVE: Toggle Commands
        if command_text in ["keyboard on", "turn on keyboard", "start keyboard"]:
            keyboard_active = True
            print("   [ACTION] Keyboard turned ON")
            trigger_action("🎙️ KEYBOARD ON")
            continue
        elif command_text in ["keyboard off", "turn off keyboard", "stop keyboard"]:
            keyboard_active = False
            print("   [ACTION] Keyboard turned OFF")
            trigger_action("🔇 KEYBOARD OFF")
            continue

        # B. If Keyboard is OFF, ignore all other speech
        if not keyboard_active:
            print(f"   [IGNORED] Keyboard is OFF. Dropped word: '{raw_text}'")
            continue

        # C. KEYBOARD ON: Action Commands
        if command_text in ["delete", "backspace"]:
            pyautogui.press('backspace')
            print("   [COMMAND] Pressed Backspace")
            trigger_action("⌨️ [BACKSPACE]")
        elif command_text in ["enter", "new line"]:
            pyautogui.press('enter')
            print("   [COMMAND] Pressed Enter")
            trigger_action("⌨️ [ENTER]")
        elif command_text in ["space", "spacebar"]:
            pyautogui.press('space')
            print("   [COMMAND] Pressed Space")
            trigger_action("⌨️ [SPACE]")
        elif command_text == "select all":
            pyautogui.hotkey('ctrl', 'a')
            print("   [COMMAND] Selected All")
            trigger_action("⌨️ [SELECT ALL]")
        elif command_text == "copy":
            pyautogui.hotkey('ctrl', 'c')
            print("   [COMMAND] Copied")
            trigger_action("⌨️ [COPY]")
        elif command_text == "paste":
            pyautogui.hotkey('ctrl', 'v')
            print("   [COMMAND] Pasted")
            trigger_action("⌨️ [PASTE]")
        elif command_text == "undo":
            pyautogui.hotkey('ctrl', 'z')
            print("   [COMMAND] Undid last action")
            trigger_action("⌨️ [UNDO]")
        else:
            # D. Standard Typing 
            pyautogui.write(raw_text + " ", interval=0.01)
            print(f"   [TYPED] '{raw_text} '")
            trigger_action("⌨️ TYPING...")

    cv2.imshow("OCCULO", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()




# import cv2
# import mediapipe as mp
# import pyautogui
# import time
# import os
# import warnings
# import math
# import queue
# import threading
# import json

# # --- NEW IMPORTS FOR VOSK ---
# from vosk import Model, KaldiRecognizer
# import pyaudio

# # ------------------ SETUP ------------------
# os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
# warnings.filterwarnings("ignore", category=UserWarning)

# pyautogui.FAILSAFE = True
# pyautogui.PAUSE = 0

# print("🚀 OCCULO HACKATHON BUILD (OFFLINE VOSK EDITION)")
# print("👁️ CURSOR: Close BOTH eyes for 1.2s to turn ON/OFF")
# print("🎙️ KEYBOARD: Say 'Keyboard on' or 'Keyboard off' to toggle typing")
# print("📝 LOGS: Verbose speech logging is ACTIVE.\n")

# # ------------------ STATE ------------------
# cursor_active = False
# keyboard_active = False  
# is_dragging = False
# scroll_mode = False

# last_left_blink_time = 0
# left_eye_closed_start = 0
# double_click_threshold = 0.4
# long_press_threshold = 0.8

# both_eyes_closed_start = 0
# toggle_locked = False      
# eyes_open_since = 0        

# action_text = ""
# action_time = 0

# screen_w, screen_h = pyautogui.size()
# prev_x, prev_y = screen_w // 2, screen_h // 2
# anchor_x, anchor_y = 0.5, 0.5  

# SENSITIVITY = 3.5  
# MACRO_SMOOTH = 0.15 
# MICRO_SMOOTH = 0.02 

# BLINK_THRESH = 0.008
# MOUTH_THRESH = 0.03

# # ------------------ SPEECH-TO-TEXT SETUP (OFFLINE) ------------------
# speech_queue = queue.Queue()

# def init_speech_engine():
#     print("🎤 Loading Offline Voice Model (this takes a few seconds)...")
    
#     # Safety check to make sure you put the model folder in the right place
#     if not os.path.exists("model"):
#         print("\n❌ CRITICAL ERROR: Could not find the 'model' folder.")
#         print("Please download it and extract it into the same folder as this script.")
#         os._exit(1)

#     model = Model("model")
#     rec = KaldiRecognizer(model, 16000)

#     p = pyaudio.PyAudio()
#     stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=8000)
#     stream.start_stream()

#     print("✅ Offline Microphone ready! Say 'Keyboard on' to start typing.")

#     while True:
#         # Read raw audio from the mic
#         data = stream.read(4000, exception_on_overflow=False)
        
#         # If Vosk detects a completed phrase
#         if rec.AcceptWaveform(data):
#             result = json.loads(rec.Result())
#             text = result.get("text", "")
            
#             if text: # Ignore empty silence
#                 print(f"\n[MIC HEARD]: '{text}'") 
#                 speech_queue.put(text)

# # Start speech engine in the background
# threading.Thread(target=init_speech_engine, daemon=True).start()

# # ------------------ INIT ------------------
# cam = cv2.VideoCapture(0)
# mp_face = mp.solutions.face_mesh
# face_mesh = mp_face.FaceMesh(refine_landmarks=True)

# def trigger_action(text):
#     global action_text, action_time
#     action_text = text
#     action_time = time.time()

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
#         current_time = time.time()

#         # -------- 1. EXTRACT LANDMARKS & CALC POSITION --------
#         nose = landmarks[1]
#         left_eye_top, left_eye_bot = landmarks[159], landmarks[145]
#         right_eye_top, right_eye_bot = landmarks[386], landmarks[374]
        
#         rel_x = (nose.x - anchor_x) * SENSITIVITY
#         rel_y = (nose.y - anchor_y) * SENSITIVITY
        
#         target_x = max(0, min(screen_w, screen_w * (0.5 + rel_x)))
#         target_y = max(0, min(screen_h, screen_h * (0.5 + rel_y)))

#         dist = math.hypot(target_x - prev_x, target_y - prev_y)
#         current_smooth = MICRO_SMOOTH if dist < 40 else MACRO_SMOOTH

#         curr_x = prev_x + (target_x - prev_x) * current_smooth
#         curr_y = prev_y + (target_y - prev_y) * current_smooth

#         # -------- 2. MOUTH (SCROLL) --------
#         mouth_dist = abs(landmarks[13].y - landmarks[14].y)
#         if mouth_dist > MOUTH_THRESH:
#             if not scroll_mode: 
#                 trigger_action("🟡 SCROLLING")
#             scroll_mode = True
#             pyautogui.scroll(int((curr_y - prev_y) * -5))
#         else:
#             scroll_mode = False
#             if cursor_active:
#                 pyautogui.moveTo(curr_x, curr_y)
#         prev_x, prev_y = curr_x, curr_y

#         # -------- 3. EYE DISTANCES --------
#         left_dist = abs(left_eye_top.y - left_eye_bot.y)
#         right_dist = abs(right_eye_top.y - right_eye_bot.y)
#         both_closed = left_dist < BLINK_THRESH and right_dist < BLINK_THRESH

#         # -------- 4. CURSOR TOGGLE (EYES ONLY) --------
#         if both_closed:
#             if not toggle_locked:
#                 if both_eyes_closed_start == 0:
#                     both_eyes_closed_start = current_time
                
#                 elapsed = current_time - both_eyes_closed_start
#                 progress = min(1.0, elapsed / 1.2)
#                 bar_w = 300
#                 cv2.rectangle(frame, (frame_w//2 - bar_w//2, frame_h//2 + 20), (frame_w//2 + bar_w//2, frame_h//2 + 40), (50, 50, 50), -1)
#                 cv2.rectangle(frame, (frame_w//2 - bar_w//2, frame_h//2 + 20), (frame_w//2 - bar_w//2 + int(bar_w * progress), frame_h//2 + 40), (0, 165, 255), -1)
                
#                 remaining = max(0, 1.2 - elapsed)
#                 cv2.putText(frame, f"CURSOR TOGGLE: {remaining:.1f}s", (frame_w//2 - 120, frame_h//2 + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)

#                 if elapsed >= 1.2:
#                     cursor_active = not cursor_active 
#                     trigger_action(f"🟢 CURSOR ON" if cursor_active else "🔴 CURSOR OFF")
#                     toggle_locked = True
#                     both_eyes_closed_start = 0 
                    
#                     if cursor_active:
#                         anchor_x, anchor_y = nose.x, nose.y
#                         prev_x, prev_y = screen_w // 2, screen_h // 2
#             else:
#                 cv2.putText(frame, "RELEASE TO RESET", (frame_w//2 - 100, frame_h//2 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
#             eyes_open_since = 0 
#         else:
#             if eyes_open_since == 0:
#                 eyes_open_since = current_time
#             if current_time - eyes_open_since > 0.2:
#                 toggle_locked = False
#                 both_eyes_closed_start = 0

#         # -------- 5. MOUSE ACTIONS --------
#         if cursor_active:
#             if left_dist < BLINK_THRESH and not both_closed:
#                 if left_eye_closed_start == 0:
#                     left_eye_closed_start = current_time

#                 if not is_dragging and (current_time - left_eye_closed_start) > long_press_threshold:
#                     pyautogui.mouseDown()
#                     is_dragging = True
#                     trigger_action("📂 DRAG START")

#             elif left_eye_closed_start != 0:
#                 if is_dragging:
#                     pyautogui.mouseUp()
#                     is_dragging = False
#                     trigger_action("📂 DRAG DROP")
#                 else:
#                     if (current_time - last_left_blink_time) < double_click_threshold:
#                         pyautogui.doubleClick()
#                         trigger_action("🖱️ DOUBLE CLICK")
#                     else:
#                         pyautogui.click()
#                         trigger_action("🖱️ LEFT CLICK")
#                     last_left_blink_time = current_time
#                 left_eye_closed_start = 0

#             if right_dist < BLINK_THRESH and not both_closed:
#                 pyautogui.rightClick()
#                 trigger_action("🖱️ RIGHT CLICK")
#                 time.sleep(0.4)

#     # -------- 6. CLEAN ACTION FLASH --------
#     if current_time - action_time < 1.2:
#         cv2.putText(frame, action_text, (frame_w//2 - 120, frame_h - 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3)
    
#     cv2.putText(frame, f"CURSOR: {'ON' if cursor_active else 'OFF'}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0) if cursor_active else (0, 0, 255), 2)
#     cv2.putText(frame, f"KEYBOARD: {'ON' if keyboard_active else 'OFF'}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0) if keyboard_active else (0, 0, 255), 2)

#     # -------- 7. PROCESS SPEECH QUEUE & COMMANDS --------
#     while not speech_queue.empty():
#         raw_text = speech_queue.get()
#         command_text = raw_text.strip().lower()

#         print(f"-> Evaluating: '{raw_text}'") 

#         # A. ALWAYS ACTIVE: Toggle Commands
#         if command_text in ["keyboard on", "turn on keyboard", "start keyboard"]:
#             keyboard_active = True
#             print("   [ACTION] Keyboard turned ON")
#             trigger_action("🎙️ KEYBOARD ON")
#             continue
#         elif command_text in ["keyboard off", "turn off keyboard", "stop keyboard"]:
#             keyboard_active = False
#             print("   [ACTION] Keyboard turned OFF")
#             trigger_action("🔇 KEYBOARD OFF")
#             continue

#         # B. If Keyboard is OFF, ignore all other speech
#         if not keyboard_active:
#             print(f"   [IGNORED] Keyboard is OFF. Dropped word: '{raw_text}'")
#             continue

#         # C. KEYBOARD ON: Action Commands
#         if command_text in ["delete", "backspace"]:
#             pyautogui.press('backspace')
#             print("   [COMMAND] Pressed Backspace")
#             trigger_action("⌨️ [BACKSPACE]")
#         elif command_text in ["enter", "new line"]:
#             pyautogui.press('enter')
#             print("   [COMMAND] Pressed Enter")
#             trigger_action("⌨️ [ENTER]")
#         elif command_text in ["space", "spacebar"]:
#             pyautogui.press('space')
#             print("   [COMMAND] Pressed Space")
#             trigger_action("⌨️ [SPACE]")
#         elif command_text == "select all":
#             pyautogui.hotkey('ctrl', 'a')
#             print("   [COMMAND] Selected All")
#             trigger_action("⌨️ [SELECT ALL]")
#         elif command_text == "copy":
#             pyautogui.hotkey('ctrl', 'c')
#             print("   [COMMAND] Copied")
#             trigger_action("⌨️ [COPY]")
#         elif command_text == "paste":
#             pyautogui.hotkey('ctrl', 'v')
#             print("   [COMMAND] Pasted")
#             trigger_action("⌨️ [PASTE]")
#         elif command_text == "undo":
#             pyautogui.hotkey('ctrl', 'z')
#             print("   [COMMAND] Undid last action")
#             trigger_action("⌨️ [UNDO]")
#         else:
#             # D. Standard Typing 
#             pyautogui.write(raw_text + " ", interval=0.01)
#             print(f"   [TYPED] '{raw_text} '")
#             trigger_action("⌨️ TYPING...")

#     cv2.imshow("OCCULO", frame)
#     if cv2.waitKey(1) & 0xFF == ord("q"):
#         break

# cam.release()
# cv2.destroyAllWindows()