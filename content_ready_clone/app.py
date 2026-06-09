import gradio as gr
from engine import generate_video

def generate_video_wrapper(audio_file, video_file, beat_division, progress=gr.Progress()):
    # 1. Validate both files are uploaded
    if not audio_file:
        gr.Warning("Please upload an audio track.")
        yield None, "Error: Missing audio track."
        return
    if not video_file:
        gr.Warning("Please upload source footage.")
        yield None, "Error: Missing source footage."
        return

    # 2. Log processing
    log_message = "Processing...\n"
    print(log_message)
    yield None, log_message

    try:
        # Call the engine function
        output_video_path = generate_video(
            audio_path=audio_file,
            video_path=video_file,
            beat_division=beat_division,
            progress=progress
        )
        # 3. Return success
        yield output_video_path, "Processing complete! Video saved to " + output_video_path
    except Exception as e:
        # 4. Return failure
        error_msg = f"Error during generation: {str(e)}"
        yield None, error_msg

# Build the Gradio UI with a dark theme
with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎵 content.ready (local)")
    gr.Markdown("### Beat-synced short-form videos. Fully local. Totally free.")

    # Row 1 — Inputs:
    with gr.Row():
        audio_input = gr.Audio(label="Upload Your Track", type="filepath")
        video_input = gr.Video(label="Upload Source Footage", sources=["upload"])

    # Row 2 — Controls:
    with gr.Row():
        beat_division_slider = gr.Slider(
            minimum=1,
            maximum=4,
            step=1,
            value=2,
            label="Cut Frequency (1=every beat, 4=every 4th beat)"
        )
        generate_btn = gr.Button("⚡ Generate Video", variant="primary")

    # Row 3 — Output:
    with gr.Row():
        video_output = gr.Video(label="Your Generated Video")
        console_log = gr.Textbox(label="Console Log", lines=5, interactive=False)

    generate_btn.click(
        fn=generate_video_wrapper,
        inputs=[audio_input, video_input, beat_division_slider],
        outputs=[video_output, console_log]
    )

if __name__ == "__main__":
    demo.launch(share=False, server_port=7860)
