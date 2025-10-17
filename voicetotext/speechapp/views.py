from django.shortcuts import render
import speech_recognition as sr

from django.shortcuts import render
import speech_recognition as sr
from pydub import AudioSegment
from pydub.utils import which
import os

# Set FFmpeg path for pydub
AudioSegment.converter = which("C:\\Users\\Jishnu s jyothish\\Downloads\\ffmpeg-8.0-full_build\\ffmpeg-8.0-full_build\\bin\\ffmpeg.exe")

def record_view(request):
    text = ""
    if request.method == "POST" and request.FILES.get('audio'):
        audio_file = request.FILES['audio']
        input_path = 'temp_input.webm'
        output_path = 'temp_output.wav'

        # Save uploaded file
        with open(input_path, 'wb+') as destination:
            for chunk in audio_file.chunks():
                destination.write(chunk)

        # Convert to PCM WAV
        try:
            sound = AudioSegment.from_file(input_path, format='webm')
            sound = sound.set_frame_rate(16000).set_channels(1).set_sample_width(2)
            sound.export(output_path, format='wav')
        except Exception as e:
            text = f"Audio conversion failed: {e}"
            return render(request, "record.html", {"text": text})

        # Transcribe
        recognizer = sr.Recognizer()
        try:
            with sr.AudioFile(output_path) as source:
                audio_data = recognizer.record(source)
                text = recognizer.recognize_google(audio_data)
        except sr.UnknownValueError:
            text = "Could not understand audio."
        except sr.RequestError:
            text = "Speech recognition service failed."
        except Exception as e:
            text = f"Unexpected error: {e}"

        # Cleanup
        if os.path.exists(input_path): os.remove(input_path)
        if os.path.exists(output_path): os.remove(output_path)

    return render(request, "record.html", {"text": text})

import os
import speech_recognition as sr
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from pydub import AudioSegment

@csrf_exempt
def transcribe_audio(request):
    if request.method == 'POST' and request.FILES.get('audio'):
        audio_file = request.FILES['audio']
        base_path = os.path.join('media', 'uploads')
        os.makedirs(base_path, exist_ok=True)
        
        # Save uploaded file
        input_path = os.path.join(base_path, audio_file.name)
        with open(input_path, 'wb+') as f:
            for chunk in audio_file.chunks():
                f.write(chunk)

        # Convert webm to wav if needed
        if input_path.endswith('.webm'):
            output_path = input_path.replace('.webm', '.wav')
            sound = AudioSegment.from_file(input_path, format='webm')
            sound.export(output_path, format='wav')
        else:
            output_path = input_path

        # Use speech recognition
        recognizer = sr.Recognizer()
        with sr.AudioFile(output_path) as source:
            audio_data = recognizer.record(source)
            try:
                text = recognizer.recognize_google(audio_data)
            except sr.UnknownValueError:
                text = "Sorry, could not understand the audio."
            except sr.RequestError:
                text = "Error: Could not connect to speech service."

        return JsonResponse({'transcript': text})

    return JsonResponse({'error': 'Invalid request'}, status=400)
