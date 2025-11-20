import os
import json
import base64
import wave
import time
import asyncio
import contextlib
from io import BytesIO

import websockets
from websockets.asyncio.client import connect

MODEL = 'models/lyria-realtime-exp'
HOST = 'generativelanguage.googleapis.com'

try:
    API_KEY = os.environ["GOOGLE_API_KEY"]
except KeyError:
    print("Error: GOOGLE_API_KEY not found. Please set the environment variable.")
    exit()

URI = f'wss://{HOST}/ws/google.ai.generativelanguage.v1alpha.GenerativeService.BidiGenerateMusic?key={API_KEY}'


@contextlib.contextmanager
def wave_file(filename, channels=2, rate=24000, sample_width=2):
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(sample_width)
        wf.setframerate(rate)
        yield wf


async def generate_music_file(
        prompt: str,
        duration_seconds: int,
        bpm: int,
        guidance: float,
        density: float
) -> str:
    output_filename = "temp_music.wav"
    sample_rate = 24000

    CHANNELS = 2
    SAMPLE_WIDTH_BYTES = 2

    print(f"Connecting to: {URI}")

    try:
        async with connect(URI, additional_headers={'Content-Type': 'application/json'}) as ws:
            print("Connection established. Sending setup...")

            await ws.send(json.dumps({
                'setup': {
                    "model": MODEL,
                }
            }))

            raw_setup_response = await ws.recv()
            setup_response = json.loads(raw_setup_response)
            print(f"Connected: {setup_response}")

            sample_rate = setup_response.get('sampleRate', sample_rate)

            bytes_per_second = sample_rate * CHANNELS * SAMPLE_WIDTH_BYTES
            target_total_bytes = bytes_per_second * duration_seconds
            total_bytes_written = 0
            print(f"Target duration: {duration_seconds}s. Target bytes: {target_total_bytes}")

            weighted_prompts = [{"text": prompt, "weight": 1.0}]
            music_config = {
                'music_generation_config': {
                    'bpm': str(bpm),
                    'guidance': guidance,
                    'density': density
                }
            }

            print(f"Sending prompt and config: {prompt}")
            await ws.send(json.dumps({"client_content": {"weighted_prompts": weighted_prompts}}))
            await ws.send(json.dumps(music_config))

            print("Sending PLAY command...")
            await ws.send(json.dumps({'playback_control': 'PLAY'}))

            with wave_file(output_filename, rate=sample_rate, channels=CHANNELS,
                           sample_width=SAMPLE_WIDTH_BYTES) as wav:
                print("Receiving audio stream...")

                async for raw_response in ws:
                    response = json.loads(raw_response)
                    server_content = response.pop('serverContent', None)
                    if server_content is None:
                        print(f'Unhandled server message: {response}')
                        continue

                    audio_chunk = server_content.pop('audioChunks', None)
                    if audio_chunk is not None:
                        b64data = audio_chunk[0]
                        pcm_data = base64.b64decode(b64data['data'])

                        wav.writeframes(pcm_data)

                        total_bytes_written += len(pcm_data)

                        if total_bytes_written >= target_total_bytes:
                            await ws.send(json.dumps({'playback_control': 'STOP'}))
                            print(f"Target audio duration ({duration_seconds}s) reached. Stopping stream.")
                            break

            print(f"Audio saved to: {output_filename}")
            return output_filename

    except Exception as e:
        print(f"An error occurred: {e}")
        return None