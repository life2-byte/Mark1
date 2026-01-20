import PyPDF2
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation
import easyocr
from PIL import Image

def extract_text(file_path):
    try:
        # PDF files
        if file_path.lower().endswith('.pdf'):
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text = text + page.extract_text()
                return text
        
        # Text files
        elif file_path.lower().endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        
        # Word documents
        elif file_path.lower().endswith('.docx'):
            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            return text
        
        # Excel files
        elif file_path.lower().endswith('.xlsx'):
            wb = load_workbook(file_path, data_only=True)
            text = ""
            for sheet in wb.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    text += " ".join([str(cell) for cell in row if cell is not None]) + "\n"
            return text
        
        # PowerPoint files
        elif file_path.lower().endswith('.pptx'):
            prs = Presentation(file_path)
            text = ""
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + "\n"
            return text
        
        # Image files (OCR)
        elif file_path.lower().endswith(('.png','.jpg','.jpeg')):
            print("Performing OCR on image file...")
            reader = easyocr.Reader(['en'])  # English
            result = reader.readtext(file_path)
            text = ' '.join([item[1] for item in result])
            return text
        
        else:
            print("Unsupported file format")
            return None
            
    except Exception as e:
        print(f"Error reading file: {e}")
        return None