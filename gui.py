import customtkinter as ctk
import tkinter as tk
from PIL import Image
import os
from link import create_clickable_link
from tkinter import filedialog
from model_ai import model
from file_attach import extract_text
import threading
from editor_syntax import editor_highlight
import time, re
from file_search import FileSearchSystem
from system_integration import volume_mute,open_application
from voice import voice_input, text_in_voice
from model_prompt import prompt_user_command



# ✅ ADD THIS FIX FOR ANTIALIAS ERROR
from PIL import Image
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.LANCZOS

# Set modern theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")
class FloatingAIButton:
    def __init__(self):
        # Floating button window
        self.button_window = ctk.CTk()
        self.button_window.overrideredirect(True)
        self.button_window.attributes('-topmost', True)
        self.button_window.attributes('-alpha', 0.2)
        
        # Screen dimensions
        self.screen_width = self.button_window.winfo_screenwidth()
        self.screen_height = self.button_window.winfo_screenheight()
        
        # Position at top-right corner - EXACT POSITION
        button_width = 60
        button_height = 60
        x_position = self.screen_width - button_width - 60  # ✅ Better position
        y_position = 500
        
        self.button_window.geometry(f'{button_width}x{button_height}+{x_position}+{y_position}')
        self.button_window.configure(fg_color='#000000')
        
        # Drag functionality variables
        self.x = 0
        self.y = 0
        self.dragging = False
        
        # Load image
        try:
            if os.path.exists("bot.png"):
                self.bot_image = ctk.CTkImage(
                    light_image=Image.open("bot.png"),
                    dark_image=Image.open("bot.png"),
                    size=(40, 40)
                )
                has_image = True
                print("✅ Image loaded successfully")
            else:
                print("❌ bot.png file not found")
                self.bot_image = None
                has_image = False
        except Exception as e:
            print(f"❌ Image load error: {e}")
            self.bot_image = None
            has_image = False

        # Modern floating button with shadow effect
        self.floating_button = ctk.CTkButton(
            self.button_window,
            image=self.bot_image if has_image else None,
            text="" if has_image else "AI",
            width=button_width,
            height=button_height,
            corner_radius=15,
            fg_color='#007AFF',
            hover_color='#0056CC',
            border_color='#0056CC',
            border_width=2,
            command=self.open_chat_window,
            font=("Segoe UI", 16, "bold") if not has_image else None
        )
        self.floating_button.pack(padx=0, pady=0)
        
        # Make window background transparent using the correct method
        self.button_window.attributes('-transparentcolor', 'black')
        
        # Bind drag events
        self.floating_button.bind("<Button-1>", self.start_drag)
        self.floating_button.bind("<B1-Motion>", self.on_drag)
        self.floating_button.bind("<ButtonRelease-1>", self.stop_drag)
        
        # Chat window reference
        self.chat_window = None

        # ✅ Voice system variables
        self.voice_active = False
        self.voice_start = "voice up"
        self.voice_down = "voice down"
        self.system_command = ["mute speaker","volume band kro","mute volume"]
        self.app_name = ["open", "launch", "start", "kholo", "chalao", "run"]
        self.search_command = ["search file", "find file", "locate file", "where is"]

        
        # ✅ Start voice system in background thread
        self.start_voice_system()
        
        print("🎯 AI Button Ready! Say 'wake up' to start voice chat")

    def start_voice_system(self):
        """Start voice trigger system in background"""
        voice_thread = threading.Thread(target=self.voice_trigger_system)
        voice_thread.daemon = True
        voice_thread.start()

    def voice_trigger_system(self):
        """Main voice trigger system - listens for wake up command"""
        while True:
            if not self.voice_active:
                try:
                    text = voice_input()
                    
                    # ✅ FIX: Check if text is valid
                    if text and text.strip():
                        text_lower = text.lower()
                        sucess=prompt_user_command(text_lower)
                        if sucess:
                            text_in_voice("mubarak ho! aapka command complete ho gaya hai")
                        continue

                    
                except Exception as e:
                    # Silent continue on errors
                    pass
                
            time.sleep(2)
    



    
    def start_drag(self, event):
        """Start dragging the button"""
        self.dragging = True
        self.x = event.x
        self.y = event.y
        self.button_window.attributes('-alpha', 0.2)

    def on_drag(self, event):
        """Handle dragging motion"""
        if self.dragging:
            x = self.button_window.winfo_x() + (event.x - self.x)
            y = self.button_window.winfo_y() + (event.y - self.y)
            self.button_window.geometry(f"+{x}+{y}")

    def stop_drag(self, event):
        """Stop dragging"""
        self.dragging = False
        self.button_window.attributes('-alpha', 0.2)
    
    def open_chat_window(self):
        if self.chat_window is None or not self.chat_window.winfo_exists():
            self.chat_window = ChatWindow(self.button_window)
            self.chat_window.parent = self
        else:
            self.chat_window.focus()
    
    def run(self):
        self.button_window.mainloop()

class ChatWindow:
    def __init__(self, parent):
        self.window = ctk.CTkToplevel(parent)
        self.window.attributes('-topmost', True)
        self.window.protocol("WM_DELETE_WINDOW", self.on_close) 
        
        # ✅ EXACT POSITION - Always top-right corner
        window_width = 420
        window_height = 600
        screen_width = self.window.winfo_screenwidth()
        
        # ✅ Fixed position - 20px from right edge, 80px from top
        x_position = screen_width - window_width - 350
        y_position = 80
        
        self.window.geometry(f'{window_width}x{window_height}+{x_position}+{y_position}')
        self.window.title("AHMED AI Assistant")
        self.window.resizable(False, False)
        
        # ... (rest of ChatWindow code remains exactly the same)
        
        # Apply modern styling
        self.setup_styles()
        
        # Initialize welcome elements list FIRST
        self.welcome_elements = []
        
        # Chat UI
        self.setup_chat_ui()
        self.is_ai_responding = False
    
    def setup_styles(self):
        # Define color scheme
        self.colors = {
            "primary": "#007AFF",
            "primary_dark": "#0056CC",
            "secondary": "#5856D6",
            "background": "#1C1C1E",
            "surface": "#2C2C2E",
            "surface_light": "#3A3A3C",
            "text_primary": "#FFFFFF",
            "text_secondary": "#8E8E93",
            "text_tertiary": "#636366",
            "success": "#34C759",
            "error": "#FF3B30",
            "warning": "#FF9500",
            "user_msg": "#1D3F63",
            "ai_msg": "#2C2C2E",
            "code_bg": "#1E1E1E",
            "select_bg": "#3D5AFE",
            "select_fg": "#FFFFFF"
        }
        
        # Configure fonts
        self.fonts = {
            "title": ("Segoe UI", 18, "bold"),
            "heading": ("Segoe UI", 16, "bold"),
            "subheading": ("Segoe UI", 14, "bold"),
            "body": ("Segoe UI", 10),
            "caption": ("Segoe UI", 11),
            "code": ("Consolas", 12),
            "button": ("Segoe UI", 12, "bold"),
            "point": ("Segoe UI", 13, "bold"),        
            "conclusion": ("Segoe UI", 14, "bold"),   
            "definition": ("Segoe UI", 13, "italic"), 
            "quote": ("Segoe UI", 12, "italic"),      
            "important": ("Segoe UI", 13, "bold"),   
            "note": ("Segoe UI", 11, "italic"),       
            "step": ("Segoe UI", 13, "bold"), 
        }

    def on_close(self):
        if hasattr(self,'parent'):
            self.parent.chat_window = None
        self.window.destroy()

    def setup_chat_ui(self, send_message=True):
        # Header with gradient
        header_frame = ctk.CTkFrame(
            self.window, 
            height=50, 
            fg_color=self.colors["surface"],
            corner_radius=0
        )
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Header content
        header_label = ctk.CTkLabel(
            header_frame,
            text="AHMED AI Assistant",
            font=self.fonts["title"],
            text_color=self.colors["text_primary"]
        )
        header_label.pack(side="left", padx=15, pady=15)
        
        # Status indicator
        status_frame = ctk.CTkFrame(header_frame, fg_color="transparent", width=80)
        status_frame.pack(side="right", padx=15, pady=15)
        status_frame.pack_propagate(False)
        
        self.status_dot = ctk.CTkLabel(
            status_frame,
            text="●",
            font=("Segoe UI", 12),
            text_color=self.colors["success"]
        )
        self.status_dot.pack(side="left", padx=(0, 5))
        
        status_text = ctk.CTkLabel(
            status_frame,
            text="Online",
            font=self.fonts["caption"],
            text_color=self.colors["text_secondary"]
        )
        status_text.pack(side="left")
        
        # Chat display area - Scrollable frame
        self.chat_frame = ctk.CTkScrollableFrame(
            self.window, 
            width=400, 
            height=420, 
            fg_color=self.colors["background"],
            corner_radius=0
        )
        self.chat_frame.pack(pady=0, padx=0, fill="both", expand=True)
        
        if send_message:
            # Welcome message with improved styling
            self.welcome_frame = ctk.CTkFrame(
                self.chat_frame, 
                fg_color="transparent"
            )
            self.welcome_frame.pack(fill="x", pady=20, padx=20)
            self.welcome_elements.append(self.welcome_frame)
            
            try:
                self.bot_image = ctk.CTkImage(
                    light_image=Image.open("bot_logo.png"),
                    dark_image=Image.open("bot_logo.png"),
                    size=(70, 70)
                )
                image_label = ctk.CTkLabel(
                    self.welcome_frame, 
                    image=self.bot_image, 
                    text=""
                )
                image_label.pack(pady=(0, 10))
                self.welcome_elements.append(image_label)
            except:
                # Fallback if image not available
                pass
            
            welcome_title = ctk.CTkLabel(
                self.welcome_frame,
                text="Hello! I'm  AHMED",
                font=self.fonts["heading"],
                text_color=self.colors["text_primary"],
                justify="center"
            )
            welcome_title.pack(pady=(0, 5))
            self.welcome_elements.append(welcome_title)
            
            welcome_subtitle = ctk.CTkLabel(
                self.welcome_frame,
                text="How can I help you today?",
                font=self.fonts["body"],
                text_color=self.colors["text_secondary"],
                justify="center"
            )
            welcome_subtitle.pack(pady=(0, 15))
            self.welcome_elements.append(welcome_subtitle)
            
            # Quick action buttons
            actions_frame = ctk.CTkFrame(self.welcome_frame, fg_color="transparent")
            actions_frame.pack(fill="x", pady=10)
            self.welcome_elements.append(actions_frame)
            
            quick_actions = [
                "Explain a concept", 
                "Write code", 
                "Debug an issue",
                "Summarize text"
            ]
            
            for action in quick_actions:
                action_btn = ctk.CTkButton(
                    actions_frame,
                    text=action,
                    font=self.fonts["caption"],
                    fg_color=self.colors["surface_light"],
                    hover_color=self.colors["surface"],
                    text_color=self.colors["text_primary"],
                    height=25,
                    width=120,
                    corner_radius=12
                )
                action_btn.pack(side="left", padx=5, pady=5)
                action_btn.configure(command=lambda a=action: self.quick_action(a))
                self.welcome_elements.append(action_btn)
        
        # Input area - Modern design
        input_frame = ctk.CTkFrame(
            self.window, 
            height=130, 
            fg_color=self.colors["surface"],
            corner_radius=0
        )
        input_frame.pack(pady=0, padx=0, fill="x")
        input_frame.pack_propagate(False)
        
        # Text widget for multi-line input with modern styling
        self.text_entry = ctk.CTkTextbox(
            input_frame,
            height=70,
            wrap="word",
            font=self.fonts["body"],
            fg_color=self.colors["surface_light"],
            border_color=self.colors["surface_light"],
            text_color=self.colors["text_primary"],
            border_width=1,
            corner_radius=12
        )
        self.text_entry.pack(padx=15, pady=(15, 5), fill="x")
        self.text_entry.bind("<Return>", self.handle_return_key)
        self.text_entry.bind("<KeyRelease>", self.auto_resize_textbox)
        
        # Placeholder text
        self.text_entry.insert("1.0", "Type your message here...")
        self.text_entry.bind("<FocusIn>", self.clear_placeholder)
        self.text_entry.bind("<FocusOut>", self.restore_placeholder)
        
        # Buttons frame
        buttons_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=15, pady=(5, 15))
        
        file_btn = ctk.CTkButton(
            buttons_frame,
            text="📎 Attach File",
            width=100,
            height=32,
            font=self.fonts["button"],
            fg_color=self.colors["surface_light"],
            hover_color=self.colors["surface"],
            border_width=1,
            border_color=self.colors["text_tertiary"],
            text_color=self.colors["text_primary"],
            corner_radius=8,
            command=self.load_file
        )
        file_btn.pack(side="left", padx=(0, 10))
        
        send_btn = ctk.CTkButton(
            buttons_frame,
            text="Send Message",
            width=120,
            height=32,
            font=self.fonts["button"],
            fg_color=self.colors["primary"],
            hover_color=self.colors["primary_dark"],
            corner_radius=8,
            command=self.send_message
        )
        send_btn.pack(side="right")

    def quick_action(self, action):
        """Handle quick action button clicks"""
        self.text_entry.delete("1.0", "end")
        self.text_entry.insert("1.0", action)
        self.send_message()

    def clear_placeholder(self, event):
        """Clear placeholder text when focused"""
        if self.text_entry.get("1.0", "end-1c") == "Type your message here...":
            self.text_entry.delete("1.0", "end")

    def restore_placeholder(self, event):
        """Restore placeholder text if empty"""
        if not self.text_entry.get("1.0", "end-1c").strip():
            self.text_entry.insert("1.0", "Type your message here...")

    def handle_return_key(self, event):
        """Handle Enter key - Send message with Enter, new line with Shift+Enter"""
        if event.state & 0x1:  # Shift key pressed
            return None  # Allow default behavior (new line)
        else:
            self.send_message()
            return "break"  # Prevent default behavior

    def auto_resize_textbox(self, event=None):
        """Auto-resize textbox based on content"""
        content = self.text_entry.get("1.0", "end-1c")
        if content == "Type your message here...":
            return
            
        lines = content.count('\n') + 1
        new_height = min(120, max(40, lines * 20))
        self.text_entry.configure(height=new_height)

    def load_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[ ("All files", "*.*")]
        )
        if file_path:
            # Show loading state
            self.show_centered_message("📎 Processing file...", "info")
            
            # Process in thread to avoid UI freeze
            thread = threading.Thread(target=self.process_file, args=(file_path,))
            thread.daemon = True
            thread.start()

    def process_file(self, file_path):
        """Process file in background thread"""
        
        extracted_text = extract_text(file_path)
        if extracted_text:
            self.window.after(0, lambda: self.show_centered_message(
                f"📎 {os.path.basename(file_path)} attached successfully!", "success"))
            self.attached_file_text = extracted_text
            self.attached_file_name = os.path.basename(file_path)
        else:
            self.window.after(0, lambda: self.show_centered_message(
                "❌ Failed to extract text from file", "error"))

    def show_centered_message(self, message, msg_type):
        """Show centered temporary message with improved styling"""
        # Create centered message frame
        msg_frame = ctk.CTkFrame(self.chat_frame, fg_color="transparent")
        msg_frame.pack(fill="x", pady=5)
        
        # Determine color based on message type
        colors = {
            "success": self.colors["success"],
            "error": self.colors["error"], 
            "warning": self.colors["warning"],
            "info": self.colors["primary"]
        }
        
        bg_color = colors.get(msg_type, self.colors["primary"])
        
        # Center the message label
        msg_label = ctk.CTkLabel(
            msg_frame,
            text=message,
            wraplength=300,
            justify="center",
            fg_color=bg_color,
            text_color="white",
            corner_radius=15,
            font=self.fonts["caption"],
            height=30
        )
        msg_label.pack(pady=5)
        
        # Remove after 2 seconds
        self.window.after(2000, lambda: self.remove_message(msg_frame))

    def remove_message(self, message_widget):
        """Remove temporary message"""
        if message_widget.winfo_exists():
            message_widget.destroy()

    def remove_welcome_elements(self):
        """Remove all welcome message elements"""
        for element in self.welcome_elements:
            if element.winfo_exists():
                element.destroy()
        self.welcome_elements.clear()

    def send_message(self, event=None):
        content = self.text_entry.get("1.0", "end-1c").strip()
        if content and content != "Type your message here..." and not self.is_ai_responding:
            # Remove welcome elements when first message is sent
            if self.welcome_elements:
                self.remove_welcome_elements()
                
            # Display user message (right side)
            self.display_user_message(content)
            self.text_entry.delete("1.0", "end")
            
            # Show loading indicator
            loading_msg = self.show_loading_indicator()
            
            # Start AI response in thread
            thread = threading.Thread(target=self.process_ai_response, args=(content, loading_msg))
            thread.daemon = True
            thread.start()

    def display_user_message(self, message):
        """Display user message on RIGHT side with modern styling"""
        message_frame = ctk.CTkFrame(self.chat_frame, fg_color="transparent")
        message_frame.pack(fill="x", pady=8, anchor="e")
        
        # Container for message with limited width
        msg_container = ctk.CTkFrame(message_frame, fg_color="transparent")
        msg_container.pack(anchor="e", padx=15)
        
        # Add timestamp
        timestamp = ctk.CTkLabel(
            msg_container,
            text=time.strftime("%H:%M"),
            font=self.fonts["caption"],
            text_color=self.colors["text_tertiary"]
        )
        timestamp.pack(anchor="e", padx=(0, 5))
        
        # Use Text widget instead of CTkLabel for selectable text
        message_text = tk.Text(
            msg_container,
            wrap="word",
            width=25,
            height=1,
            bg=self.colors["user_msg"],
            fg="white",
            font=self.fonts["body"],
            border=0,
            relief="flat",
            padx=15,
            pady=10,
            selectbackground=self.colors["select_bg"],
            selectforeground=self.colors["select_fg"],
            cursor="arrow"
        )
        message_text.insert("1.0", message)
        message_text.config(state="disabled")
        
        # Auto-adjust height
        lines = message.count('\n') + 1
        message_text.config(height=lines)
        
        # Bind right-click context menu
        message_text.bind("<Button-3>", lambda e: self.show_context_menu(e, message_text))
        
        message_text.pack(padx=5, pady=2, anchor="e")

    def show_loading_indicator(self):
        """Show typing indicator like ChatGPT on LEFT side"""
        loading_frame = ctk.CTkFrame(self.chat_frame, fg_color="transparent")
        loading_frame.pack(fill="x", pady=8, anchor="w")
        
        # Container for loading message
        msg_container = ctk.CTkFrame(loading_frame, fg_color="transparent")
        msg_container.pack(anchor="w", padx=15)
        
        # AI avatar
        try:
            bot_avatar = ctk.CTkImage(
                light_image=Image.open("bot_logo.png"),
                dark_image=Image.open("bot_logo.png"),
                size=(30, 30)
            )
            avatar_label = ctk.CTkLabel(msg_container, image=bot_avatar, text="")
            avatar_label.pack(side="left", padx=(0, 10))
        except:
            pass
        
        # Typing animation
        typing_dots = ctk.CTkLabel(
            msg_container,
            text="● ● ●",
            font=("Segoe UI", 16),
            text_color=self.colors["text_tertiary"]
        )
        typing_dots.pack(side="left")
        
    
        self.animate_typing(typing_dots)
        
        return loading_frame

    def animate_typing(self, label):
        """Animate typing dots"""
        def update_dots(count):
            if label.winfo_exists():
                dots = "●" * count + "○" * (3 - count)
                label.configure(text=dots)
                next_count = (count % 3) + 1
                self.window.after(500, update_dots, next_count)
        
        update_dots(1)

    def process_ai_response(self, user_message, loading_msg):
        """Process AI response in background thread"""
        self.is_ai_responding = True
        
        try:
            # Combine with file content if attached
            if hasattr(self, 'attached_file_text') and self.attached_file_text:
                full_prompt = f"File: {self.attached_file_name}\nContent: {self.attached_file_text}\n\nQuestion: {user_message}"
                # Clear attached file after use
                del self.attached_file_text
                del self.attached_file_name
            else:
                full_prompt = user_message
            
            # Get AI response
            ai_response = model(full_prompt)
            
            # Schedule UI update in main thread
            self.window.after(0, self.display_ai_response, ai_response, loading_msg)
            
        except Exception as e:
            error_msg = f"Sorry, I encountered an error: {str(e)}"
            self.window.after(0, self.display_ai_response, error_msg, loading_msg)
        
        finally:
            self.is_ai_responding = False

    def display_ai_response(self, message, loading_msg):
        """Display AI response with special formatting for code/equations"""

        if loading_msg.winfo_exists():
            loading_msg.destroy()

        self.split_and_display_message(message)

    def split_and_display_message(self, message):
        """Split message into code blocks and regular text, display separately"""
        parts = message.split('```')
        
        for i, part in enumerate(parts):
            if part.strip(): 
                if i % 2 == 0:  
                    self.display_regular_text(part.strip())
                else: 
                    self.display_code_block(part.strip())

    def display_code_block(self, code_text):
        """Display only code in a special block with copy option"""
        code_frame = ctk.CTkFrame(self.chat_frame, fg_color="transparent")
        code_frame.pack(fill="x", pady=8, anchor="w")
        
        # Code container with dark background
        code_container = ctk.CTkFrame(
            code_frame, 
            fg_color=self.colors["code_bg"], 
            corner_radius=12
        )
        code_container.pack(anchor="w", padx=15, fill="x")
        
        # Header with language label and copy button
        header_frame = ctk.CTkFrame(code_container, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=(10, 0))
        
        # Language label (you could detect language here)
        lang_label = ctk.CTkLabel(
            header_frame,
            text="Code",
            font=self.fonts["caption"],
            text_color=self.colors["text_secondary"]
        )
        lang_label.pack(side="left")
        
        # Copy button
        copy_btn = ctk.CTkButton(
            header_frame,
            text="Copy",
            width=60,
            height=25,
            fg_color=self.colors["surface_light"],
            hover_color=self.colors["surface"],
            text_color=self.colors["text_primary"],
            corner_radius=6,
            font=self.fonts["caption"],
            command=lambda: self.copy_to_clipboard(code_text)
        )
        copy_btn.pack(side="right")
        
        # Code text area - SELECTABLE
        line_count = code_text.count('\n') + 1
        dynamic_height = min(20, max(4, line_count))
        
        code_display = tk.Text(
            code_container,
            height=dynamic_height,
            bg=self.colors["code_bg"],
            fg="#FFFFFF",
            font=self.fonts["code"],
            wrap="word",
            border=0,
            relief="flat",
            padx=10,
            pady=10,
            selectbackground=self.colors["select_bg"],
            selectforeground=self.colors["select_fg"],
            cursor="xterm"  # Text cursor
        )
        code_display.pack(padx=0, pady=(5, 10), fill="x")
        
        # Insert code text
        code_display.insert("1.0", code_text)
        
        # Apply syntax highlighting
        editor_highlight(code_display, code_text)
        
        # Make it read-only but selectable
        code_display.config(state="disabled")
        
        # Bind right-click context menu
        code_display.bind("<Button-3>", lambda e: self.show_context_menu(e, code_display))

    def display_regular_text(self, message):
        """Display regular AI response on LEFT side with improved typography and SELECTABLE text"""
        if not message.strip():
            return
        
        # Main message frame
        message_frame = ctk.CTkFrame(self.chat_frame, fg_color="transparent")
        message_frame.pack(fill="x", pady=8, anchor="w")
        
        # Container for alignment
        msg_container = ctk.CTkFrame(message_frame, fg_color="transparent")
        msg_container.pack(anchor="w", padx=15, fill="x")
        
        # AI avatar
        try:
            bot_avatar = ctk.CTkImage(
                light_image=Image.open("bot_logo.png"),
                dark_image=Image.open("bot_logo.png"),
                size=(30, 30)
            )
            avatar_label = ctk.CTkLabel(msg_container, image=bot_avatar, text="")
            avatar_label.pack(side="left", padx=(0, 10))
        except:
            pass
        
        # Text container - using Text widget for selectable text
        text_container = tk.Frame(msg_container, bg=self.colors["background"])
        text_container.pack(side="left", fill="x", expand=True)
        
        # Process message for different text styles with SELECTABLE text
        self.process_text_styles(message, text_container)

    def process_text_styles(self, message, container):
        """Process message to apply different text styles with SELECTABLE text widgets"""
        lines = message.split('\n')
        
        for i, line in enumerate(lines):
            if not line.strip():
                continue
            
            # Handle URLs
            urls = re.findall(r'(https?://\S+)', line)
            if urls:
                for url in urls:
                    link_label = create_clickable_link(url, container)
                    link_label.pack(anchor="w", pady=2)
                continue
            
            # Create selectable text widget for each line
            text_widget = tk.Text(
                container,
                wrap="word",
                width=35,
                height=1,
                bg=self.colors["background"],
                border=0,
                relief="flat",
                padx=0,
                pady=2,
                selectbackground=self.colors["select_bg"],
                selectforeground=self.colors["select_fg"],
                cursor="xterm",
                font=self.get_font_for_line(line)  # Get appropriate font
            )
            
            # Configure text color based on line type
            text_widget.config(fg=self.get_color_for_line(line))
            
            # Insert text
            text_widget.insert("1.0", line)
            text_widget.config(state="disabled")
            
            # Auto-adjust height
            line_length = len(line)
            wrapped_lines = max(1, (line_length // 35) + 1)
            text_widget.config(height=wrapped_lines)
            
            # Bind right-click context menu
            text_widget.bind("<Button-3>", lambda e, widget=text_widget: self.show_context_menu(e, widget))
            
            text_widget.pack(anchor="w", pady=(8 if i > 0 else 0, 3), fill="x")

    def get_font_for_line(self, line):
        """Get appropriate font for line based on content"""
        # Points/Bullets
        if line.startswith(('•', '- ', '* ', '→ ', '> ')):
            return self.fonts["point"]
        # Important text
        elif line.lower().startswith(('important:', 'note:', 'warning:', 'caution:')):
            return self.fonts["important"]
        # Steps
        elif line.strip().startswith(tuple(f"{i}." for i in range(1, 21))):
            return self.fonts["step"]
        # Quotes
        elif line.startswith(('"', "'", "“")):
            return self.fonts["quote"]
        # Headings (short lines without ending punctuation)
        elif (len(line) < 60 and not line.endswith('.') and not line.endswith('?') and
              not line.startswith('-') and not line.startswith('*') and
              (line.upper() == line or any(c.isdigit() for c in line) or ':' in line)):
            return self.fonts["subheading"]
        # Regular text
        else:
            return self.fonts["body"]

    def get_color_for_line(self, line):
        """Get appropriate text color for line based on content"""
        # Important text
        if line.lower().startswith(('important:', 'note:', 'warning:', 'caution:')):
            return self.colors["warning"]
        # Quotes
        elif line.startswith(('"', "'", "“")):
            return self.colors["text_tertiary"]
        # Headings
        elif (len(line) < 60 and not line.endswith('.') and not line.endswith('?') and
              not line.startswith('-') and not line.startswith('*') and
              (line.upper() == line or any(c.isdigit() for c in line) or ':' in line)):
            return self.colors["text_primary"]
        # Regular text
        else:
            return self.colors["text_secondary"]

    def show_context_menu(self, event, text_widget):
        """Show right-click context menu for copy options"""
        context_menu = tk.Menu(self.window, tearoff=0)
        context_menu.add_command(label="Copy", 
                               command=lambda: self.copy_from_widget(text_widget))
        context_menu.add_separator()
        context_menu.add_command(label="Select All", 
                               command=lambda: self.select_all_text(text_widget))
        
        # Show the context menu at cursor position
        try:
            context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            context_menu.grab_release()

    def copy_from_widget(self, text_widget):
        """Copy selected text from any text widget"""
        try:
            selected_text = text_widget.get("sel.first", "sel.last")
            if selected_text:
                self.window.clipboard_clear()
                self.window.clipboard_append(selected_text)
                self.show_centered_message("✓ Copied to clipboard!", "success")
        except:
            # If no text selected, copy all text
            all_text = text_widget.get("1.0", "end-1c")
            if all_text:
                self.window.clipboard_clear()
                self.window.clipboard_append(all_text)
                self.show_centered_message("✓ Copied to clipboard!", "success")

    def select_all_text(self, text_widget):
        """Select all text in the widget"""
        text_widget.tag_add("sel", "1.0", "end")
        text_widget.mark_set("insert", "1.0")
        text_widget.see("1.0")

    def copy_to_clipboard(self, text):
        """Copy text to clipboard with feedback"""
        self.window.clipboard_clear()
        self.window.clipboard_append(text)
        # Show copy confirmation
        self.show_centered_message("✓ Copied to clipboard!", "success")

