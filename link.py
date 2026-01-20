import webbrowser
import customtkinter as ctk

def create_clickable_link(url,container):
    link_label = ctk.CTkLabel(
        container,
        text=url,
        text_color = "blue",
        cursor = "hand2",
        font = ("bold", 15, "underline")

    )
    link_label.bind("<Button-1>", lambda e: open_url(url))
    return link_label

def open_url(url):
    webbrowser.open(url)
    