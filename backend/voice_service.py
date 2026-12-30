import speech_recognition as sr

def convert_voice_to_text():

    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("Speak something...")
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(
            audio,
            language="en-IN"
        )

        return text

    except sr.UnknownValueError:
        return "Could not understand audio"

    except sr.RequestError:
        return "Speech service unavailable"