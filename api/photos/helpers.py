import colorsys

# not used,  -- could add search/filter based on average color by converting it to a category upon creation
# hex code -> color field stored so it can be indexed and easily filtered


def categorize_color(hex_color: str) -> str:
    """
    categorizes a hex color into one of:
    black, grey, white, red, orange, yellow, green, blue, pink, purple
    """
    hex_color = hex_color.strip().lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join([c * 2 for c in hex_color])

    # Convert to RGB 0–1 range
    r = int(hex_color[0:2], 16) / 255.0
    g = int(hex_color[2:4], 16) / 255.0
    b = int(hex_color[4:6], 16) / 255.0

    # Convert to HSV for hue-based classification
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h_deg = h * 360

    # --- Lightness-based neutral detection ---
    if v < 0.15:
        return "black"
    if s < 0.1:
        if v > 0.85:
            return "white"
        return "grey"

    # --- Hue-based classification ---
    if h_deg < 15 or h_deg >= 345:
        return "red"
    if 15 <= h_deg < 45:
        return "orange"
    if 45 <= h_deg < 75:
        return "yellow"
    if 75 <= h_deg < 170:
        return "green"
    if 170 <= h_deg < 250:
        return "blue"
    if 250 <= h_deg < 310:
        return "purple"
    if 310 <= h_deg < 345:
        return "pink"

    # fallback
    return "grey"
