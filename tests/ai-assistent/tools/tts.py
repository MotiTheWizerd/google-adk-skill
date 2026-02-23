import os
import subprocess
import tempfile
import urllib.request
import fal_client


VOICE_URL = "https://storage.googleapis.com/falserverless/model_tests/zonos/demo_voice_zonos.wav"
TMP_PATH = os.path.join(tempfile.gettempdir(), "tts_output.mp3")


def _play_audio(url: str):
    """Download audio and auto-play on Windows using PowerShell MediaPlayer."""
    urllib.request.urlretrieve(url, TMP_PATH)
    abs_path = os.path.abspath(TMP_PATH).replace("\\", "/")
    ps_script = f"""
Add-Type -AssemblyName presentationCore
$player = New-Object System.Windows.Media.MediaPlayer
$player.Open([Uri]::new("file:///{abs_path}"))
Start-Sleep -Milliseconds 500
$player.Play()
while (-not $player.NaturalDuration.HasTimeSpan) {{ Start-Sleep -Milliseconds 100 }}
$dur = [math]::Ceiling($player.NaturalDuration.TimeSpan.TotalSeconds)
Start-Sleep -Seconds $dur
$player.Close()
"""
    subprocess.run(["powershell", "-c", ps_script], capture_output=True)


async def speak_text(text: str):
    """Send text to fal.ai TTS and play the audio."""
    print(f"[TTS] generating speech...")
    try:
        handler = await fal_client.submit_async(
            "fal-ai/minimax/voice-clone",
            arguments={
                "audio_url": VOICE_URL,
                "text": text,
                "model": "speech-02-hd",
            },
        )

        async for event in handler.iter_events(with_logs=True):
            if isinstance(event, fal_client.Completed):
                print(f"[TTS] done in {event.metrics.get('inference_time', '?'):.1f}s")

        result = await handler.get()

        # Extract audio URL
        audio_url = None
        if isinstance(result, dict):
            if "audio" in result:
                audio = result["audio"]
                audio_url = audio.get("url") if isinstance(audio, dict) else audio
            elif "url" in result:
                audio_url = result["url"]

        if audio_url:
            print("[TTS] playing...")
            _play_audio(audio_url)
        else:
            print(f"[TTS] no audio url in response")

    except Exception as e:
        print(f"[TTS] ERROR: {type(e).__name__}: {e}")
