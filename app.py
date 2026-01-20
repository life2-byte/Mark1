
import customtkinter as ctk
import json, os
from app_resolvver import get_hybrid_apps


class MainApp:
    def __init__(self):
        self.ai_button = None
        self.node_process = None
        
    def run(self):
        
        self.ai_button = FloatingAIButton()
        self.ai_button.run()

if __name__ == "__main__":
    # --- Execution & JSON Saving ---
    all_apps = get_hybrid_apps()

    formatted_data = []
    for name, path in all_apps.items():
        formatted_data.append({"name": name, "path": path})
    try:
        with open("app_paths.json", "w", encoding='utf-8') as f:
            json.dump(formatted_data, f, indent=4, ensure_ascii=False)
        print(f"\n✅ Total {len(formatted_data)} Hybrid Apps updated in app_paths.json")
    except Exception as e:
        print(f"❌ JSON Save Error: {e}")

    print(f"\n✅ Total {len(formatted_data)} Hybrid Apps saved to app_paths.json")
    from gui import FloatingAIButton
    app = MainApp()
    app.run()



## pyinstaller --noconfirm --onefile --windowed --icon="bot.ico" --collect-all "customtkinter" --collect-all "easyocr" --collect-all "scipy" --hidden-import="scipy._cyutility" --hidden-import="scipy.special.cython_special" --add-data "bot.png;." --add-data "bot_logo.png;." --hidden-import="gui" --hidden-import="model_ai" --hidden-import="voice" --hidden-import="app_resolvver" --hidden-import="model_prompt" --hidden-import="system_integration" --hidden-import="file_search" --hidden-import="file_attach" --hidden-import="editor_syntax" --hidden-import="link" --name "Mark1_Ultimate" app.py
#pyinstaller --noconfirm --onedir --windowed --icon="bot.ico" --add-data "bot.png;." --add-data "bot_logo.png;." --collect-all "customtkinter" --collect-all "easyocr" --collect-all "scipy" --name "Mark1_Pro" app.py