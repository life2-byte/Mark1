import subprocess
from model_ai import model
import json
import os
from system_integration import open_application,type_text, volume_mute, volume_up, volume_down, screen_brightness_up, screen_brightness_down, screenshot
from file_search import FileSearchSystem
from voice import text_in_voice


def prompt_user_command(input):
    with open("app_paths.json", "r", encoding='utf-8') as f:
            data1 = json.load(f)
    
            all_app_names = ", ".join([item['name'] for item in data1])
            user_query = input
    prompt = f"""
### SYSTEM ROLE:
You are the Command Router for Mark 1. Your ONLY job is to convert user input into RAW commands. 
NO conversational text. NO explanations. NO notes. 

### AVAILABLE APPLICATIONS (STRICT LIST):
[{all_app_names}]

### CAPABILITIES & FORMATS:
1. OPEN APP: open [Exact Name from list]
2. FIND FILE: find [file_name]
3. WEB SEARCH: search [query]
4. CHAT: chat [Your response]
5. TYPE TEXT: 
   type [app_name]
   [The actual content to be typed]
6. VOLUME CONTROL: [mute/unmute]
7. BRIGHTNESS: brightness_[up/down]
8. SCREENSHOT: screenshot

### STRICT RULES:
- Hardware commands (volume, brightness, screenshot) must be returned EXACTLY as shown above.
- For Volume: Use 'mute', or 'unmute'.
- For Brightness: Use 'brightness up' or 'brightness down'.
- For Screenshot: Use 'screenshot'.
- For TYPE TEXT: First line must be 'type [app_name]', followed by the content to type on new lines no additional text just pinpoint when asking type first line type [app name] from second line to end of line what user need to write about code about paragraph etc.

### EXAMPLES:
User: "awaaz barhao" -> volume up
User: "screen ki light kam karo" -> brightness_down
User: "take a screenshot" -> screenshot
User: "mute the pc" -> volume mute

### EXECUTION:
User Query: {user_query}
Command:"""

    response = model(prompt).strip()
    words = response.lower().split()

    if not words:
        pass # Kuch nahi suna
    
    action = words[0] # Pehla word (open/find/search)
    data = " ".join(words[1:]) # Baaki saara kuch (app ya file ka naam)

    if action == "open":
        action1 = data
        open_application(data)
        print(f"🚀 Opening: {action1}")
        # open_application(data)
    elif action == "find":
        file = FileSearchSystem()
        file.smart_file_search(data)
        print(f"🔍 Searching PC: {data}")
        # search_files_system(data)
    elif action == "search":
        chrome = None
        for item in data1:
            if item['name'].lower() == "google chrome":
                chrome = item
                break
            
        if chrome:
            # Profile check logic
            user_data_dir = os.path.join(os.environ['LOCALAPPDATA'], r"Google\Chrome\User Data")
            profile_to_use = "Default"
            if os.path.exists(os.path.join(user_data_dir, "Profile 1")):
                profile_to_use = "Profile 1"
            
            # Asli kaam yahan hoga (Pyautogui ki zaroorat nahi)
        
            url = f"https://www.google.com/search?q={data}"
        
        # Ye command Chrome kholay gi, Profile set karay gi aur Search bhi kar degi!
            subprocess.Popen([chrome['path'], url, f"--profile-directory={profile_to_use}"])
        
            text_in_voice(f"🌐 Web Search: {data} successfully opened.")
        else:
            text_in_voice("❌ Error: JSON mein 'google chrome' nahi mila!")
    elif action == "type":
        # 1. Response ko lines mein split karo
        lines = response.splitlines() # Ye \n aur \r dono ko handle kar leta hai
        
        if len(lines) >= 2:
            first_line = lines[0].strip()
            target_app = first_line[5:].strip() # "type " ke baad jo bhi hai wo app hai
            
            content_to_type = "\n".join(lines[1:])
            
            # 3. Execution
            print(f"🚀 Targeted App: '{target_app}'")
            open_application(target_app)
            
            import time
            time.sleep(4) # Thoda extra time taaki bhari apps (Word/VS Code) khul jayein
            
            print(f"⌨️ Typing {len(content_to_type)} characters...")
            type_text(content_to_type)
        else:
            print("❌ Error: AI response format is incomplete (Needs Action Line + Content).")
    elif action == "mute":
        volume_mute()
    elif action == "unmute":
        volume_mute()
    elif action == "brightness_up":
        screen_brightness_up()
    elif action == "brightness_down":
        screen_brightness_down()
    elif action == "screenshot":
        screenshot()

    else:
        text_in_voice(f"🤖 Mark 1: {response}") # Simple chat

