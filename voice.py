import speech_recognition as sr
import pyttsx3
import pyaudio

def voice_input():
    record = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio_data = record.listen(source)
        try:
            text = record.recognize_google(audio_data)
            print(f"You said: {text}")
            return text
        except sr.UnknownValueError:
            print("Sorry, I did not understand that.")
            return None
        except sr.RequestError:
            print("Could not request results; check your network connection.")
            return None
        
def text_in_voice(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()


#in case to change voice input
"""
def voice_input():
    record = sr.Recognizer()
    
    # ✅ FIX: Optimized settings for continuous speech
    record.pause_threshold = 2.0       # ✅ 2 seconds of silence before stopping
    record.energy_threshold = 4000     # ✅ Higher threshold for better detection
    record.dynamic_energy_threshold = True
    record.non_speaking_duration = 0.5 # ✅ Shorter non-speaking duration
    
    with sr.Microphone() as source:
        print("🎤 Listening (speak now)...")
        
        # ✅ FIX: Better noise adjustment
        record.adjust_for_ambient_noise(source, duration=1)
        
        try:
            # ✅ FIX: More generous timing
            audio_data = record.listen(
                source, 
                timeout=15,            # ✅ 15 seconds to start speaking
                phrase_time_limit=12   # ✅ 12 seconds maximum phrase length
            )
            
            print("🔍 Processing your speech...")
            text = record.recognize_google(audio_data, language='en-US')
            
            if text and len(text.strip()) > 2:
                print(f"🎯 You said: {text}")
                return text.strip()
            else:
                print("❌ Speech too short")
                return None
                
        except sr.WaitTimeoutError:
            print("⏰ No speech detected - try speaking louder")
            return None
        except sr.UnknownValueError:
            print("🔇 Could not understand audio - please speak clearly")
            return None
        except sr.RequestError as e:
            print(f"🌐 Network error: {e}")
            return None
        except Exception as e:
            print(f"⚠️ Error: {e}")
            return None
"""
