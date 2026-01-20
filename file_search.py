import os
import subprocess
import pyautogui
import time
from voice import text_in_voice
from model_ai import model  # AI model import
import json

class FileSearchSystem:
    def __init__(self):
        self.search_results = []
    
    def search_files_system(self, filename, file_types=None):
        """System mein file search karega aur location pe navigate karega"""
        print(f"🔍 Searching for: {filename}")
        text_in_voice(f"Searching for {filename}")
        
        self.search_results = []
        
        try:
            # Method 1: Windows built-in search (fastest)
            if not file_types:
                self.windows_search(filename)
            
            # Method 2: OS walk (more thorough)
            if not self.search_results:
                self.os_walk_search(filename, file_types)
            
            # Method 3: Specific locations
            if not self.search_results:
                self.common_locations_search(filename)
            
            # Show results and navigate
            if self.search_results:
                self.handle_search_results()
            else:
                text_in_voice("No files found")
                print("❌ No files found")
                
        except Exception as e:
            print(f"❌ Search error: {e}")
            text_in_voice("Search failed")

    def windows_search(self, filename):
        """Windows built-in search use karega"""
        try:
            # Search in all drives
            drives = ['C:', 'D:', 'E:', 'F:']
            
            for drive in drives:
                if os.path.exists(drive):
                    cmd = f'dir /s /b "{drive}\\{filename}"'
                    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
                    
                    if result.stdout:
                        files = [f.strip() for f in result.stdout.split('\n') if f.strip()]
                        self.search_results.extend(files[:5])  # Limit results
                        
        except subprocess.TimeoutExpired:
            print("⏰ Search timeout")
        except Exception as e:
            print(f"Windows search error: {e}")

    def os_walk_search(self, filename, file_types=None):
        """OS walk se search karega"""
        common_paths = [
            os.path.expanduser("~\\Documents"),
            os.path.expanduser("~\\Downloads"), 
            os.path.expanduser("~\\Desktop"),
            "C:\\Users",
            "D:\\" if os.path.exists("D:\\") else None
        ]
        
        # Filter out None paths
        common_paths = [p for p in common_paths if p and os.path.exists(p)]
        
        for search_path in common_paths:
            try:
                for root, dirs, files in os.walk(search_path):
                    for file in files:
                        if filename.lower() in file.lower():
                            full_path = os.path.join(root, file)
                            self.search_results.append(full_path)
                            
                            # Limit results for performance
                            if len(self.search_results) >= 10:
                                return
            except Exception as e:
                print(f"Search in {search_path} failed: {e}")

    def common_locations_search(self, filename):
        """Common locations mein directly search karega"""
        common_folders = [
            "Downloads", "Documents", "Desktop", "Pictures", "Videos", "Music"
        ]
        
        for folder in common_folders:
            folder_path = os.path.expanduser(f"~\\{folder}")
            if os.path.exists(folder_path):
                try:
                    for file in os.listdir(folder_path):
                        if filename.lower() in file.lower():
                            full_path = os.path.join(folder_path, file)
                            self.search_results.append(full_path)
                except:
                    pass

    def handle_search_results(self):
        """Search results handle karega aur navigation offer karega"""
        print(f"✅ Found {len(self.search_results)} files:")
        
        for i, file_path in enumerate(self.search_results[:5], 1):
            file_name = os.path.basename(file_path)
            folder_path = os.path.dirname(file_path)
            print(f"{i}. {file_name}")
            print(f"   📁 Location: {folder_path}")
        
        # Ask user if they want to navigate
        text_in_voice(f"Found {len(self.search_results)} files. Do you want to open the location?")
        
        # Auto-navigate to first result
        if self.search_results:
            self.navigate_to_file(self.search_results[0])

    def navigate_to_file(self, file_path):
        """File ki location pe navigate karega"""
        try:
            folder_path = os.path.dirname(file_path)
            file_name = os.path.basename(file_path)
            
            print(f"🗺️ Navigating to: {folder_path}")
            text_in_voice(f"Opening location of {file_name}")
            
            # Method 1: Open folder and select file
            subprocess.Popen(f'explorer /select,"{file_path}"')
            
            # Method 2: Just open the folder
            # subprocess.Popen(f'explorer "{folder_path}"')
            
            # Method 3: Focus on file in File Explorer
            time.sleep(2)  # Wait for explorer to open
            pyautogui.hotkey('ctrl', 'l')  # Focus address bar
            time.sleep(0.5)
            pyautogui.write(file_name)  # Type filename to highlight it
            time.sleep(1)
            
            print("✅ Navigation complete!")
            
        except Exception as e:
            print(f"❌ Navigation failed: {e}")
            text_in_voice("Navigation failed")

    # def smart_file_search(self, command):
    #     """Smart file search based on voice command"""
    #     command_lower = command.lower()
        
    #     response = model(command)
    #     # Extract filename from different command patterns
    #     patterns = [
    #         "search file ", "find file ", "locate file ",
    #         "where is ", "find ", "search for "
    #     ]
        
    #     filename = ""
    #     for pattern in patterns:
    #         if pattern in command_lower:
    #             filename = command_lower.split(pattern)[1].strip()
    #             break
        
    #     if not filename:
    #         # If no specific pattern, try to extract filename
    #         words = command_lower.split()
    #         for word in words:
    #             if '.' in word:  # Likely a filename with extension
    #                 filename = word
    #                 break
    #         if not filename:
    #             filename = ' '.join(words[-2:])  # Last 2 words as filename
        
    #     if filename:
    #         # Determine file type from command
    #         file_types = []
    #         if "document" in command_lower or "doc" in command_lower:
    #             file_types = ["documents"]
    #         elif "image" in command_lower or "photo" in command_lower or "picture" in command_lower:
    #             file_types = ["images"] 
    #         elif "video" in command_lower:
    #             file_types = ["videos"]
    #         elif "code" in command_lower or "program" in command_lower:
    #             file_types = ["code"]
            
    #         self.search_files_system(filename, file_types)
    #         return True
        
    #     return False
    
    def smart_file_search(self, command):
        """Voice command se sirf file name nikalne ke liye AI ka istemal"""
    
        response = command.lower()
    

    
        if response.lower() != "none" and response != "":
            print(f"🎯 AI Extracted FileName: {response}")
            # Ab is response ko apne search function mein bhej do
            self.search_files_system(response)
            return True


