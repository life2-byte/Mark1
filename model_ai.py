import requests



# def model(user_message):
#     response = requests.post(
#         "http://localhost:11434/api/generate",
#         json={
#             "model": "llama3.2:3b", 
#             "prompt": user_message,
#             "stream": False
#         }
#     )
#     return response.json()["response"]





from groq import Groq

# API Key yahan dalein
client = (api_key = "YOUR_API")

def model(prompt):
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="llama-3.3-70b-versatile", # Best for Mark 1 logic
            temperature=0, # Strictness ke liye 0 zaroori hai
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Error: {e}"
    
