import tkinter as tk
from pygments.lexers import get_lexer_by_name
from pygments import lex


colors = {
    'Keyword': '#C586C0',      # Purple - def, class, if, return
    'String': '#CE9178',       # Orange - "text"
    'Comment': '#6A9955',      # Green - # comment
    'Number': '#B5CEA8',       # Light Green - 25, 42
    'Name.Function': '#DCDCAA', # Light Yellow - hello_world, __init__
    'Name.Class': '#4EC9B0',   # Cyan - TestClass
    'Operator': '#D4D4D4',     # White - =, >, +
    'Name.Builtin': '#4FC1FF', # Blue - print, True
}

def editor_highlight(code_display, code_text):
    for tagname, color in colors.items():
        code_display.tag_configure(tagname, foreground=color)

    try:
        # Get Python lexer
        lexer = get_lexer_by_name("python")
        print("✅ Pygments lexer loaded successfully!")
        
        # Apply syntax highlighting
        code_display.delete(1.0, "end")
        
        for token, value in lex(code_text, lexer):
            token_type = str(token)
            start_pos = code_display.index("end-1c")
            code_display.insert("end", value)
            end_pos = code_display.index("end-1c")
            
            # Apply colors based on token type
            if 'Keyword' in token_type:
                code_display.tag_add('Keyword', start_pos, end_pos)
            elif 'String' in token_type:
                code_display.tag_add('String', start_pos, end_pos)
            elif 'Comment' in token_type:
                code_display.tag_add('Comment', start_pos, end_pos)
            elif 'Number' in token_type:
                code_display.tag_add('Number', start_pos, end_pos)
            elif 'Name.Function' in token_type:
                code_display.tag_add('Name.Function', start_pos, end_pos)
            elif 'Name.Class' in token_type:
                code_display.tag_add('Name.Class', start_pos, end_pos)
            elif 'Operator' in token_type:
                code_display.tag_add('Operator', start_pos, end_pos)
            elif 'Name.Builtin' in token_type:
                code_display.tag_add('Name.Builtin', start_pos, end_pos)
        
        print("✅ Syntax highlighting applied with colors!")
        
    except Exception as e:
        # Fallback: plain text
        code_display.insert(1.0, code_text)
        print(f"❌ Error: {e}")
    
