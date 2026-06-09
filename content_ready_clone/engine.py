import os
import time
import random
import traceback
import librosa
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips

def generate_video(audio_path, video_path, beat_division, progress=None) -> str:
    """
    Generates a beat-synced video by cutting a source video at the detected beats of an audio track.
    """
    video_source = None
    audio_clip = None
    intermediate_clips = []

    try:
        # --- Step 1: Audio Analysis ---
        if progress:
            progress(0, desc="Analyzing audio...")
        print(f"Loading audio: {audio_path}")

        # Load audio and detect tempo/beats
        y, sr = librosa.load(audio_path, sr=None)
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)

        # Convert tempo from a 1D array to a scalar if needed
        if hasattr(tempo, "item"):
            tempo = tempo.item()

        beat_times = librosa.frames_to_time(beat_frames, sr=sr)

        if len(beat_times) < 2:
            raise ValueError("Could not detect enough beats in the audio to make cuts.")

        # Apply beat division: keep every Nth beat (beat_division)
        beat_division = int(beat_division)
        filtered_beats = [beat_times[i] for i in range(0, len(beat_times), beat_division)]

        # Ensure we have at least a start and end point
        if len(filtered_beats) < 2:
            raise ValueError(f"With beat division {beat_division}, there are not enough beats left.")

        print(f"Detected BPM: {tempo:.1f} | Total cut points: {len(filtered_beats)}")

        # --- Step 2: Video Clip Assembly ---
        if progress:
            progress(0.3, desc="Processing video clips...")

        video_source = VideoFileClip(video_path)
        source_duration = video_source.duration

        # Ensure the source video is long enough
        max_duration_needed = 0
        for i in range(len(filtered_beats) - 1):
            dur = filtered_beats[i+1] - filtered_beats[i]
            if dur > max_duration_needed:
                max_duration_needed = dur

        if source_duration < max_duration_needed:
            raise ValueError(
                f"Source video (duration: {source_duration:.2f}s) is too short. "
                f"Longest beat interval is {max_duration_needed:.2f}s."
            )

        for i in range(len(filtered_beats) - 1):
            t_start = filtered_beats[i]
            t_end = filtered_beats[i+1]
            duration = t_end - t_start

            # Find a random start point such that start + duration <= source_duration
            max_start = source_duration - duration
            # Ensure max_start is at least 0 (handles floating point inaccuracies)
            if max_start < 0:
                max_start = 0
                duration = source_duration

            rand_start = random.uniform(0, max_start)

            # Extract subclip
            subclip = video_source.subclip(rand_start, rand_start + duration)
            intermediate_clips.append(subclip)

        if progress:
            progress(0.6, desc="Concatenating clips...")

        # Concatenate video clips
        final_video = concatenate_videoclips(intermediate_clips, method="compose")

        # --- Step 3: Audio Sync + Export ---
        if progress:
            progress(0.8, desc="Syncing audio and exporting...")

        # We need the duration of the concatenated video to trim properly
        final_duration = final_video.duration

        # Load audio as an AudioFileClip
        audio_clip = AudioFileClip(audio_path)

        # Trim audio to exactly the duration of the video
        if audio_clip.duration > final_duration:
            audio_clip = audio_clip.subclip(0, final_duration)

        final_video = final_video.set_audio(audio_clip)

        # Make sure output directory exists
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)

        timestamp = int(time.time())
        output_filename = f"output_{timestamp}.mp4"
        output_path = os.path.join(output_dir, output_filename)

        print(f"Exporting video to {output_path}...")
        final_video.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            fps=30,
            preset="ultrafast",
            threads=4,
            logger=None # Suppress moviepy logging
        )

        print(f"Export complete: {output_path}")
        return output_path

    except Exception as e:
        error_msg = f"Error in generate_video: {str(e)}"
        print(error_msg)
        traceback.print_exc()
        raise ValueError(error_msg)

    finally:
        # Clean up resources to free memory
        print("Cleaning up resources...")
        if video_source:
            video_source.close()
        if audio_clip:
            audio_clip.close()
        for clip in intermediate_clips:
            try:
                clip.close()
            except:
                pass
