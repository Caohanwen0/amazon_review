import whisper

def transcribe(video_path, return_text = True):
    model = whisper.load_model("large")
    result = model.transcribe(video_path)
    if return_text:
        return result["text"]
    else:
        return result

# Example usage
transcription = transcribe("video/dawkins_christianity.mp3")
print(transcription)
