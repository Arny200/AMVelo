"""Generate AMVelo favicon assets: green bike icon for tabs, complete logo for bookmarks."""
import os
from PIL import Image, ImageDraw, ImageFont

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
GREEN_BIKE = "#238b52"       # light-theme --greenway
GREEN_TEXT = "#335d4a"       # light-theme --green-dark
GREEN_ACCENT = "#7caa8f"     # brand-period color
BACKGROUND = "#fbfcfa"       # light-theme --paper


def draw_bike_icon(size, background=None, padding=0.1):
    """Draw an anti-aliased AMVelo bike icon at the given size."""
    supersample = 4
    render_size = size * supersample
    if background is None:
        canvas = Image.new("RGBA", (render_size, render_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        corner_radius = render_size * 18 / 64
        draw.rounded_rectangle(
            (0, 0, render_size - 1, render_size - 1),
            radius=corner_radius,
            fill=GREEN_BIKE,
        )
        foreground = (255, 255, 255)
    else:
        canvas = Image.new("RGB", (render_size, render_size), background)
        draw = ImageDraw.Draw(canvas)
        foreground = tuple(int(GREEN_BIKE[i:i+2], 16) for i in (1, 3, 5))
    pad = render_size * padding
    scale = (render_size - 2 * pad) / 64

    def point(px, py):
        return pad + px * scale, pad + py * scale

    radius = 10.5 * scale
    stroke = max(2, round(3 * scale))
    front, rear = point(16, 43), point(48, 43)
    for center in (front, rear):
        draw.ellipse(
            (center[0] - radius, center[1] - radius, center[0] + radius, center[1] + radius),
            outline=foreground,
            width=stroke,
        )
    frame = [(16, 43), (28, 23), (40, 43), (16, 43)]
    draw.line([point(*item) for item in frame], fill=foreground, width=stroke, joint="curve")
    draw.line(
        [point(28, 23), point(38, 23), point(36, 23), point(48, 43)],
        fill=foreground,
        width=stroke,
        joint="curve",
    )
    draw.ellipse(
        (front[0] - stroke / 2, front[1] - stroke / 2, front[0] + stroke / 2, front[1] + stroke / 2),
        fill=foreground,
    )
    draw.ellipse(
        (rear[0] - stroke / 2, rear[1] - stroke / 2, rear[0] + stroke / 2, rear[1] + stroke / 2),
        fill=foreground,
    )
    return canvas.resize((size, size), Image.LANCZOS)


def draw_complete_logo(size):
    """Draw the complete AMVelo logo: bike icon + 'AMVelo' text."""
    canvas = Image.new("RGB", (size, size), (252, 252, 250))
    draw = ImageDraw.Draw(canvas)

    icon_size = int(size * 0.45)
    icon = draw_bike_icon(icon_size, background=(252, 252, 250), padding=0.15)
    canvas.paste(icon, (int(size * 0.08), int(size * 0.3)))

    text_x = size // 2 + 5
    text_y = size // 2 - int(size * 0.12)

    try:
        font = ImageFont.truetype("arialbd.ttf", int(size * 0.25))
    except (OSError, IOError):
        font = ImageFont.load_default()

    green_rgb = tuple(int(GREEN_TEXT[i:i+2], 16) for i in (1, 3, 5))

    am_width = draw.textlength("AM", font=font)
    draw.text((text_x, text_y), "AM", fill=green_rgb, font=font)
    v_width = draw.textlength("V", font=font)
    draw.text((text_x + am_width, text_y), "V", fill=green_rgb, font=font)
    draw.text((text_x + am_width + v_width, text_y), "elo", fill=green_rgb, font=font)

    return canvas


def generate_svg_favicon():
    """Generate the high-resolution SVG favicon."""
    svg_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <rect width="64" height="64" rx="18" fill="{GREEN_BIKE}"/>
  <g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="16" cy="43" r="10.5" stroke-width="3"/>
    <circle cx="48" cy="43" r="10.5" stroke-width="3"/>
    <path d="m16 43 12-20 12 20H16Zm12-20h10m-5 0 15 20" stroke-width="3"/>
    <circle cx="16" cy="43" r="1.5" fill="#fff" stroke="none"/>
    <circle cx="48" cy="43" r="1.5" fill="#fff" stroke="none"/>
  </g>
</svg>'''
    svg_path = os.path.join(STATIC_DIR, "favicon.svg")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f"Created {svg_path}")


def generate_all():
    os.makedirs(STATIC_DIR, exist_ok=True)

    # 1. SVG favicon — green bike icon for browser tabs
    generate_svg_favicon()

    # 2. PNG favicons — green bike icon (for browsers without SVG support)
    for size in [16, 32, 48]:
        icon = draw_bike_icon(size)
        png_path = os.path.join(STATIC_DIR, f"favicon-{size}x{size}.png")
        icon.save(png_path, "PNG")
        print(f"Created {png_path}")

    # 3. ICO file — combines 16, 32, 48 for maximum browser compatibility
    ico_path = os.path.join(STATIC_DIR, "favicon.ico")
    draw_bike_icon(32).save(
        ico_path, "ICO", sizes=[(16, 16), (32, 32), (48, 48)]
    )
    print(f"Created {ico_path}")

    # 4. Complete logo — bike + "AMVelo" text for Opera/bookmark favorites
    for size in [180, 192, 512]:
        logo = draw_complete_logo(size)
        if size == 180:
            png_path = os.path.join(STATIC_DIR, "apple-touch-icon.png")
        else:
            png_path = os.path.join(STATIC_DIR, f"android-chrome-{size}x{size}.png")
        logo.save(png_path, "PNG")
        print(f"Created {png_path}")

    print("\nAll favicon assets generated successfully!")


if __name__ == "__main__":
    generate_all()

