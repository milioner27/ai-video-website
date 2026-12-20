import spaces  # ZeroGPU ke liye sab se pehle import karna hai

import os
import subprocess
import tempfile

import gradio as gr
import torch
from diffusers import AutoencoderKLWan, UniPCMultistepScheduler, WanPipeline
from diffusers.utils import export_to_video
from PIL import Image

MODEL_ID = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"
NEGATIVE = "blurry, distorted, low quality, deformed hands, watermark, text"

vae = AutoencoderKLWan.from_pretrained(
    MODEL_ID, subfolder="vae", torch_dtype=torch.float32
)
pipe = WanPipeline.from_pretrained(
    MODEL_ID, vae=vae, torch_dtype=torch.bfloat16
)
pipe.scheduler = UniPCMultistepScheduler.from_config(
    pipe.scheduler.config, flow_shift=3.0
)
pipe.to("cuda")


def _save(frames):
    folder = tempfile.mkdtemp()
    video_path = os.path.join(folder, "video.mp4")
    export_to_video(frames, video_path, fps=24)
    last = frames[-1]
    if not isinstance(last, Image.Image):
        import numpy as np

        arr = np.asarray(last)
        if arr.dtype != "uint8":
            arr = (arr * 255).clip(0, 255).astype("uint8")
        last = Image.fromarray(arr)
    last_path = os.path.join(folder, "last_frame.png")
    last.convert("RGB").save(last_path)
    return video_path, last_path


def _make_clip(prompt, aspect_ratio, seconds, image=None, seed=42):
    width, height = (480, 832) if aspect_ratio == "9:16" else (832, 480)
    kwargs = dict(
        prompt=prompt.strip(),
        negative_prompt=NEGATIVE,
        height=height,
        width=width,
        num_frames=int(seconds) * 24 + 1,  # 3s=73, 5s=121 frames
        num_inference_steps=16,  # free quota bachane ke liye
        guidance_scale=5.0,
        generator=torch.Generator(device="cuda").manual_seed(seed),
    )
    if image is not None:
        try:
            frames = pipe(image=image.resize((width, height)), **kwargs).frames[0]
            return _save(frames)
        except TypeError:
            pass  # purana diffusers image= support nahi karta, text se bana do
    frames = pipe(**kwargs).frames[0]
    return _save(frames)


@spaces.GPU(duration=120)
def generate_video(prompt, aspect_ratio, seconds):
    """Ek clip: 2, 3 ya 5 second. Video ke sath last frame bhi milta hai,
    taake usi se agla clip jod kar 8 ya 10 second banaya ja sake."""
    if not prompt or not prompt.strip():
        raise gr.Error("Prompt likho pehle.")
    return _make_clip(prompt, aspect_ratio, seconds)


@spaces.GPU(duration=120)
def extend_video(prompt, aspect_ratio, last_frame, seconds):
    """Pichle clip ke last frame se agla clip banao (continuation)."""
    if not prompt or not prompt.strip():
        raise gr.Error("Prompt likho pehle.")
    image = None
    if last_frame:
        image = Image.open(last_frame).convert("RGB")
    return _make_clip(
        prompt + ", continue the same scene, same character, same camera",
        aspect_ratio,
        seconds,
        image=image,
        seed=123,
    )


def stitch_videos(first, second):
    """Do clips ko jod kar ek video banao. Ye CPU par chalta hai, GPU quota nahi lagta."""
    if not first or not second:
        raise gr.Error("Dono videos do pehle.")
    import imageio_ffmpeg

    out = os.path.join(tempfile.mkdtemp(), "full_video.mp4")
    cmd = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-y",
        "-i", first, "-i", second,
        "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]",
        "-map", "[v]", "-r", "24", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        out,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise gr.Error("Videos jodne mein error: " + result.stderr[-300:])
    return out


with gr.Blocks(title="Jano AI Video Generator") as demo:
    gr.Markdown(
        "# Jano AI Video Generator\n"
        "Wan 2.2 model, free ZeroGPU par. 8 ya 10 second ke liye website "
        "khud do clips bana kar jod deti hai."
    )
    prompt = gr.Textbox(label="Prompt (English)", lines=3)
    aspect = gr.Radio(["9:16", "16:9"], value="9:16", label="Size")
    seconds = gr.Radio([2, 3, 5], value=5, label="Seconds (ek clip)")
    button = gr.Button("Generate Video", variant="primary")
    output = gr.Video(label="Result")
    last_frame = gr.Image(label="Last frame (agla clip jodne ke liye)", type="filepath")
    button.click(
        fn=generate_video,
        inputs=[prompt, aspect, seconds],
        outputs=[output, last_frame],
        api_name="generate_video",
    )

    gr.Markdown("## Agla clip (Extend)")
    extend_seconds = gr.Radio([3, 5], value=5, label="Seconds")
    extend_button = gr.Button("Generate Next Clip")
    extend_output = gr.Video(label="Next clip")
    extend_last = gr.Image(label="Last frame", type="filepath")
    extend_button.click(
        fn=extend_video,
        inputs=[prompt, aspect, last_frame, extend_seconds],
        outputs=[extend_output, extend_last],
        api_name="extend_video",
    )

    gr.Markdown("## Do clips jodo (Stitch)")
    stitch_button = gr.Button("Join Both Clips")
    stitch_output = gr.Video(label="Full 8 / 10 second video")
    stitch_button.click(
        fn=stitch_videos,
        inputs=[output, extend_output],
        outputs=stitch_output,
        api_name="stitch_videos",
    )

if __name__ == "__main__":
    demo.queue().launch()
