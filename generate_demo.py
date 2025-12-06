"""Generate demo images for README"""
import cv2
import numpy as np

# Golden angle
GOLDEN_ANGLE = np.pi * (3 - np.sqrt(5))

def generate_spiral_demo():
    """Generate golden spiral pattern demo image"""
    size = 400
    img = np.zeros((size, size, 3), dtype=np.uint8)
    img[:] = 40  # Dark background

    center = size // 2
    r_max = size // 2 - 20
    n_points = 72
    power = 2.0

    points = []
    for i in range(n_points):
        theta = i * GOLDEN_ANGLE
        r = r_max * ((i / (n_points - 1)) ** power) if i > 0 else 0
        x = int(center + r * np.cos(theta))
        y = int(center + r * np.sin(theta))
        points.append((x, y, r))

    # Draw points with size gradient
    for x, y, r in points:
        # Size: small at center, large at edge
        point_size = int(3 + 12 * (r / r_max))

        # Color by zone
        if r < r_max / 3:
            color = (0, 255, 0)    # Green - Fovea (HD)
        elif r < 2 * r_max / 3:
            color = (0, 255, 255)  # Yellow - Parafovea (MD)
        else:
            color = (0, 0, 255)    # Red - Periphery (LD)

        cv2.circle(img, (x, y), point_size, color, -1)

    # Add legend
    cv2.putText(img, "Golden Spiral Sampling", (10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(img, "72 points, power=2.0", (10, 55),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    # Legend
    cv2.circle(img, (20, size - 80), 8, (0, 255, 0), -1)
    cv2.putText(img, "Fovea (HD)", (35, size - 75),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    cv2.circle(img, (20, size - 55), 8, (0, 255, 255), -1)
    cv2.putText(img, "Parafovea (MD)", (35, size - 50),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

    cv2.circle(img, (20, size - 30), 8, (0, 0, 255), -1)
    cv2.putText(img, "Periphery (LD)", (35, size - 25),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)

    cv2.imwrite('images/spiral_pattern.png', img)
    print("Generated: images/spiral_pattern.png")


def generate_clarity_demo():
    """Generate 3-layer clarity comparison"""
    size = 200

    # Create a test pattern (checkerboard with details)
    pattern = np.zeros((size, size), dtype=np.uint8)
    for i in range(size):
        for j in range(size):
            if (i // 20 + j // 20) % 2 == 0:
                pattern[i, j] = 200
            else:
                pattern[i, j] = 50
            # Add fine details
            if (i % 10 < 2) or (j % 10 < 2):
                pattern[i, j] = min(255, pattern[i, j] + 30)

    # HD layer (original)
    hd = pattern.copy()

    # MD layer (4x downsample + blur)
    md = cv2.resize(pattern, (size//4, size//4))
    md = cv2.resize(md, (size, size))
    md = cv2.GaussianBlur(md, (3, 3), 0)

    # LD layer (8x downsample + strong blur)
    ld = cv2.resize(pattern, (size//8, size//8))
    ld = cv2.resize(ld, (size, size))
    ld = cv2.GaussianBlur(ld, (9, 9), 0)

    # Combine into one image
    margin = 10
    canvas = np.zeros((size + 60, size * 3 + margin * 4, 3), dtype=np.uint8)
    canvas[:] = 40

    def place(img, col, title):
        x = margin + col * (size + margin)
        y = 40
        canvas[y:y+size, x:x+size] = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        cv2.putText(canvas, title, (x + 10, 25),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    place(hd, 0, "HD - Fovea")
    place(md, 1, "MD - Parafovea")
    place(ld, 2, "LD - Periphery")

    cv2.imwrite('images/clarity_layers.png', canvas)
    print("Generated: images/clarity_layers.png")


def generate_comparison():
    """Generate retina vs uniform sampling comparison"""
    size = 300

    # Uniform grid
    uniform = np.zeros((size, size, 3), dtype=np.uint8)
    uniform[:] = 40
    step = size // 9
    for i in range(9):
        for j in range(9):
            x = step // 2 + j * step
            y = step // 2 + i * step
            cv2.circle(uniform, (x, y), 8, (100, 100, 255), -1)
    cv2.putText(uniform, "Uniform Sampling", (10, 25),
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    cv2.putText(uniform, "81 points", (10, 50),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    # Golden spiral
    spiral = np.zeros((size, size, 3), dtype=np.uint8)
    spiral[:] = 40
    center = size // 2
    r_max = size // 2 - 20

    for i in range(72):
        theta = i * GOLDEN_ANGLE
        r = r_max * ((i / 71) ** 2)
        x = int(center + r * np.cos(theta))
        y = int(center + r * np.sin(theta))
        point_size = int(3 + 8 * (r / r_max))

        if r < r_max / 3:
            color = (0, 255, 0)
        elif r < 2 * r_max / 3:
            color = (0, 255, 255)
        else:
            color = (0, 0, 255)
        cv2.circle(spiral, (x, y), point_size, color, -1)

    cv2.putText(spiral, "Retina Sampling", (10, 25),
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    cv2.putText(spiral, "72 points (bio-inspired)", (10, 50),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    # Combine
    margin = 20
    canvas = np.zeros((size, size * 2 + margin * 3, 3), dtype=np.uint8)
    canvas[:] = 30
    canvas[:, margin:margin+size] = uniform
    canvas[:, margin*2+size:margin*2+size*2] = spiral

    cv2.imwrite('images/comparison.png', canvas)
    print("Generated: images/comparison.png")


if __name__ == "__main__":
    import os
    os.makedirs('images', exist_ok=True)

    generate_spiral_demo()
    generate_clarity_demo()
    generate_comparison()

    print("\nAll demo images generated!")
