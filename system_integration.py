import json
import pyautogui
import time
import subprocess
import os
import threading
from model_ai import model  # AI model import
from voice import text_in_voice, voice_input  # Voice functions import

# ==============================
#   APPLICATION COMMANDS
# ==============================


def get_app_commands_dict():
    """JSON se dictionary return kare (name -> path)"""
    app_dict = {}
    
    with open("app_paths.json", "r", encoding='utf-8') as f:
        data = json.load(f)
        for app in data:
            app_dict[app['name']] = app['path']
    
    return app_dict

app_commands = get_app_commands_dict()
# ==============================
#     SYSTEM CONTROLS
# ==============================
def volume_up():
    pyautogui.press('volumeup')
    text_in_voice("Volume increased")
    print("Volume increased.")

def volume_down():
    pyautogui.press('volumedown')
    text_in_voice("Volume decreased")
    print("Volume decreased.")

def volume_mute():
    pyautogui.press('volumemute')
    text_in_voice("Volume muted")
    print("Volume muted/unmuted.")

def screen_brightness_up():
    pyautogui.press('brightnessup')
    text_in_voice("Brightness increased")
    print("Brightness increased.")

def screen_brightness_down():
    pyautogui.press('brightnessdown')
    text_in_voice("Brightness decreased")
    print("Brightness decreased.")

def screenshot():
    img = pyautogui.screenshot()
    img.save("screenshot.png")
    text_in_voice("Screenshot taken")
    print("Screenshot saved as screenshot.png")



def type_text(text):
    """Type text wherever cursor is"""
    try:
        pyautogui.write(text, interval=0.03)
        print(f"⌨️ Typing: {text}")
        return True
    except Exception as e:
        print(f"❌ Typing error: {e}")
        return False

def open_application(input):
    # File check: Agar file na ho toh error na aaye
    if not os.path.exists("app_paths.json"):
        print("❌ Error: app_paths.json file nahi mili. Pehle resolver chalao.")
        return
    try:
        with open("app_paths.json", "r", encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ JSON Load Error: {e}")
        return{}
    
    all_app_names = ", ".join([item['name'] for item in data])
    response = input


    response = response.replace('"', '').replace("'", "").strip()
    
    print(f"AI Selected: {response}")

    if response.lower() == "none":
        text_in_voice("❌ No match found for this application.")
        return

    found_path = None
    for item in data:
        if item['name'].lower() == response.lower():
            found_path = item['path']
            break
    
    if found_path:  
        try:
            os.startfile(found_path)
            text_in_voice(f"🚀 {response} open successfully...")
        except Exception as e:
            text_in_voice(f"❌ File launch error: {e}")
    else:
        text_in_voice(f"❌ '{response}' path is not available.")


# ==============================
#     MAIN EXECUTION
# ==============================
