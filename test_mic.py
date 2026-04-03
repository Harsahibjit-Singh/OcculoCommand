import speech_recognition as sr

recognizer = sr.Recognizer()

print("Searching for microphone...")
try:
    with sr.Microphone() as source:
        print("🎤 Microphone connected! Adjusting for background noise (2 seconds)...")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        
        print("🗣️ Please say something clearly...")
        # Listen for up to 5 seconds
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
        
        print("⏳ Processing with Google...")
        text = recognizer.recognize_google(audio)
        print(f"✅ SUCCESS! I heard: '{text}'")

except sr.WaitTimeoutError:
    print("❌ ERROR: I listened, but didn't hear any sound. Is your mic muted?")
except sr.UnknownValueError:
    print("❌ ERROR: I heard sound, but couldn't understand the words.")
except Exception as e:
    print(f"❌ SYSTEM ERROR: {e}")