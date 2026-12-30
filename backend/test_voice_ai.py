from voice_service import convert_voice_to_text
from ai_service import generate_ai_response

voice_text = convert_voice_to_text()

print("Your Voice:", voice_text)

if voice_text != "Could not understand audio":
    answer = generate_ai_response(voice_text)
    print("AI Response:", answer)