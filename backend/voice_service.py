
import io
import speech_recognition as sr


def convert_voice_to_text(audio_bytes: bytes) -> str:
    recognizer = sr.Recognizer()

    try:
        audio_file = io.BytesIO(audio_bytes)

        with sr.AudioFile(audio_file) as source:
            audio = recognizer.record(source)

        text = recognizer.recognize_google(
            audio,
            language="en-IN"
        )

        return text

    except sr.UnknownValueError:
        return "Could not understand audio"

    except sr.RequestError:
        return "Speech service unavailable"

    except Exception:
        return "Audio processing failed. Please record again."
