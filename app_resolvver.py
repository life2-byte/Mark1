import os
import win32com.client
import glob
import json
import subprocess

def get_asli_path(shortcut_path):
    try:
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(shortcut_path)
        return shortcut.Targetpath
    except:
        return None

def get_hybrid_apps():
    app_final_list = {}

    # --- PART 1: System & Modern Apps (PowerShell) ---
    print("Scanning System Apps...")
    try:
        cmd = 'PowerShell "Get-StartApps | ConvertTo-Json"'
        result = subprocess.check_output(cmd, shell=True).decode('utf-8')
        system_apps = json.loads(result)
        for app in system_apps:
            name = app['Name'].lower()
            aumid = app['AppID']
            # Default behavior: UWP apps ko shell command format mein save karo
            app_final_list[name] = f"shell:appsFolder\\{aumid}"
    except Exception as e:
        print(f"System scan error: {e}")

    # --- PART 2: Desktop EXE Apps (Shortcuts) ---
    print("Scanning Desktop Shortcuts...")
    shortcut_locations = [
        os.path.join(os.environ['ProgramData'], 'Microsoft', 'Windows', 'Start Menu', 'Programs'),
        os.path.join(os.environ['AppData'], 'Microsoft', 'Windows', 'Start Menu', 'Programs')
    ]
    
    for folder in shortcut_locations:
        for file_path in glob.iglob(os.path.join(folder, "**", "*.lnk"), recursive=True):
            name = os.path.basename(file_path).replace(".lnk", "").lower()
            exe_path = get_asli_path(file_path)
            
            # Agar asli .exe path mil jaye, toh usey System ID se replace kar do (better accuracy)
            if exe_path and exe_path.endswith(".exe"):
                app_final_list[name] = exe_path
                
    return app_final_list

# --- Execution & JSON Saving ---
all_apps = get_hybrid_apps()

formatted_data = []
for name, path in all_apps.items():
    formatted_data.append({"name": name, "path": path})

with open("app_paths.json", "w", encoding='utf-8') as f:
    json.dump(formatted_data, f, indent=4, ensure_ascii=False)

print(f"\n✅ Total {len(formatted_data)} Hybrid Apps saved to app_paths.json")

