from moviepy import VideoClip, TextClip, CompositeVideoClip
from PIL import Image, ImageOps, ImageDraw, ImageFont
import glob
import numpy as np

author_file = open('no.txt', 'r', encoding='utf-8')
author_list = [line.strip() for line in author_file.readlines() if line.strip()]

# Configuration
TARGET_SIZE = (1080, 1080)  # Your canvas size
VIDEO_SIZE = (1920, 1080)  # Final video size
FPS = 30

# Gather frames
frames = sorted(glob.glob("frame*.*"))

def fit_in_canvas(path, size=TARGET_SIZE):
    """Open an image, scale to fit within the canvas, pad to exact size."""
    img = Image.open(path).convert("RGB")
    img.thumbnail(size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", size, (0, 0, 0))
    x = (size[0] - img.width) // 2
    y = (size[1] - img.height) // 2
    canvas.paste(img, (x, y))
    return np.array(canvas)

def add_text_to_canvas(frame_np, frame_number):
    """Create a new video frame with the original frame on the right and text on the left."""
    # Create base canvas
    canvas = Image.new("RGB", VIDEO_SIZE, (30, 30, 30))  # Dark gray background

    # Paste the frame on the right
    frame_img = Image.fromarray(frame_np)
    canvas.paste(frame_img, (VIDEO_SIZE[0] - TARGET_SIZE[0], 0))

    # Draw text on the left
    draw = ImageDraw.Draw(canvas)
    font_size = 50
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    # fetch the username

    current = author_list[frame_number - 1] if frame_number - 1 < len(author_list) else "unknown"
    

    text_lines = [
        f"Frame {frame_number}",
        f"This frame is made by {current}",
        "Add-to-the-image",
        "thank you moviepy",
        f"{frame_number}/{len(frames)}",
        f"perc. {(frame_number/len(frames))*100:.2f}%",
        "",
        "addtoTheVideo"
        "made with ♥",
        "by freesmart"
    ]
    
    # Vertical spacing
    y_text = 50
    for line in text_lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        draw.text(((VIDEO_SIZE[0] - TARGET_SIZE[0] - w)//2, y_text), line, font=font, fill=(255, 255, 255))
        y_text += h + 20

    # Draw avatar bottom-left 256x256 from ../avatars/{current}.png
    avatar_size = (256, 256)
    avatar_path = f"../avatars/{current}.png"
    try:
        avatar = Image.open(avatar_path).convert("RGBA")
        avatar = ImageOps.fit(avatar, avatar_size, Image.Resampling.LANCZOS)
    except Exception:
        avatar = Image.new("RGBA", avatar_size, (80, 80, 80, 255))

    # Create circular mask and apply it
    mask = Image.new("L", avatar_size, 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.ellipse((0, 0, avatar_size[0], avatar_size[1]), fill=255)
    avatar.putalpha(mask)

    # Paste avatar onto canvas at bottom-left
    pos = (0, VIDEO_SIZE[1] - avatar_size[1])
    canvas.paste(avatar, pos, avatar)

    return np.array(canvas)

def make_frame(t):
    index = min(int(t * FPS), len(frames) - 1)
    frame_np = fit_in_canvas(frames[index])
    return add_text_to_canvas(frame_np, index + 1)

duration = len(frames) / FPS
clip = VideoClip(make_frame, duration=duration)

# Export (MP4 H.264)
clip.write_videofile(
    "output.mp4",
    codec="libx264",
    fps=FPS,
    preset="fast",       # compression vs speed tradeoff
    bitrate="3000k",     # adjust lower for smaller file
    audio=False
)

author_file.close()