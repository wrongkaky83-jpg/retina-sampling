"""
Retina Sampling - Golden Spiral Fovea Simulation

Simulates biological retina sampling pattern:
- Golden spiral (Fermat spiral) arrangement
- Dense center, sparse periphery
- 3 clarity layers (HD/MD/LD) like fovea/parafovea/periphery
"""

import cv2
import numpy as np
from typing import List, Tuple


class RetinaSampler:
    """
    Golden Spiral Retina Sampler

    Simulates the photoreceptor distribution in human retina:
    - Fovea (center): High density, high resolution
    - Parafovea: Medium density
    - Periphery: Low density, low resolution
    """

    # Golden angle (radians) ≈ 137.5°
    GOLDEN_ANGLE = np.pi * (3 - np.sqrt(5))

    def __init__(self, num_points: int = 72, power: float = 2.0):
        """
        Args:
            num_points: Number of sampling points (default: 72)
            power: Controls density distribution (higher = more center-focused)
        """
        self.num_points = num_points
        self.power = power

    def sample(self, image: np.ndarray,
               center_x: float = 0.5,
               center_y: float = 0.5,
               radius: float = 0.4) -> Tuple[List[Tuple[int, int, float]], np.ndarray, np.ndarray, np.ndarray]:
        """
        Sample image using golden spiral pattern

        Args:
            image: Input image (grayscale or color)
            center_x, center_y: Gaze center (0-1 ratio)
            radius: Sampling radius (0-1 ratio of image size)

        Returns:
            points: List of (x, y, r) sampling coordinates
            hd_layer: High definition layer (fovea)
            md_layer: Medium definition layer (parafovea)
            ld_layer: Low definition layer (periphery)
        """
        h, w = image.shape[:2]

        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        # Calculate actual coordinates
        cx = int(center_x * w)
        cy = int(center_y * h)
        r_max = int(radius * min(w, h))

        # Generate spiral points
        points = []
        for i in range(self.num_points):
            theta = i * self.GOLDEN_ANGLE
            r = r_max * ((i / (self.num_points - 1)) ** self.power) if i > 0 else 0

            x = int(cx + r * np.cos(theta))
            y = int(cy + r * np.sin(theta))

            if 0 <= x < w and 0 <= y < h:
                points.append((x, y, r))

        # Create 3 clarity layers
        crop_size = r_max * 2
        half = crop_size // 2

        x1, y1 = max(0, cx - half), max(0, cy - half)
        x2, y2 = min(w, cx + half), min(h, cy + half)

        cropped = gray[y1:y2, x1:x2]

        # Resize to standard size
        target_size = 64
        if cropped.shape[0] > 0 and cropped.shape[1] > 0:
            hd_layer = cv2.resize(cropped, (target_size, target_size))
        else:
            hd_layer = np.zeros((target_size, target_size), dtype=np.uint8)

        # MD: 4x downsample + blur
        md_layer = cv2.resize(hd_layer, (target_size//4, target_size//4))
        md_layer = cv2.resize(md_layer, (target_size, target_size))
        md_layer = cv2.GaussianBlur(md_layer, (3, 3), 0)

        # LD: 8x downsample + strong blur
        ld_layer = cv2.resize(hd_layer, (target_size//8, target_size//8))
        ld_layer = cv2.resize(ld_layer, (target_size, target_size))
        ld_layer = cv2.GaussianBlur(ld_layer, (9, 9), 0)

        return points, hd_layer, md_layer, ld_layer

    def create_composite(self, hd: np.ndarray, md: np.ndarray, ld: np.ndarray) -> np.ndarray:
        """
        Create fovea-like composite image blending 3 layers
        """
        size = hd.shape[0]
        composite = np.zeros_like(hd)

        center = size // 2
        r_inner = size // 6
        r_outer = size // 3

        for y in range(size):
            for x in range(size):
                dist = np.sqrt((x - center)**2 + (y - center)**2)

                if dist < r_inner:
                    composite[y, x] = hd[y, x]
                elif dist < r_outer:
                    composite[y, x] = md[y, x]
                else:
                    composite[y, x] = ld[y, x]

        return composite

    def visualize_points(self, image: np.ndarray,
                         points: List[Tuple[int, int, float]],
                         point_size: int = 3) -> np.ndarray:
        """
        Visualize sampling points on image
        """
        if len(image.shape) == 2:
            vis = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            vis = image.copy()

        if not points:
            return vis

        r_max = max(p[2] for p in points)
        r_inner = r_max / 3
        r_outer = 2 * r_max / 3

        for x, y, r in points:
            if r < r_inner:
                color = (0, 255, 0)   # Green - HD zone
            elif r < r_outer:
                color = (0, 255, 255) # Yellow - MD zone
            else:
                color = (0, 0, 255)   # Red - LD zone

            cv2.circle(vis, (x, y), point_size, color, -1)

        return vis


def process_video(input_path: str, output_path: str,
                  gaze_x: float = 0.5, gaze_y: float = 0.5,
                  max_frames: int = 0):
    """
    Process video with retina sampling visualization

    Args:
        input_path: Input video path
        output_path: Output video path
        gaze_x, gaze_y: Gaze position (0-1)
        max_frames: Max frames to process (0 = all)
    """
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print(f"Error: Cannot open video: {input_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    print(f"Input: {input_path}")
    print(f"  Size: {w}x{h}, FPS: {fps}, Frames: {total}")
    print(f"  Gaze: ({gaze_x:.2f}, {gaze_y:.2f})")

    # Output size
    panel = 200
    margin = 10
    out_w = panel * 3 + margin * 4
    out_h = panel * 2 + margin * 3

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (out_w, out_h))

    sampler = RetinaSampler(num_points=72, power=2.0)
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if max_frames > 0 and frame_count >= max_frames:
            break

        # Sample
        points, hd, md, ld = sampler.sample(frame, gaze_x, gaze_y, radius=0.2)
        composite = sampler.create_composite(hd, md, ld)

        # Create visualization panel
        canvas = np.zeros((out_h, out_w, 3), dtype=np.uint8)
        canvas[:] = 30

        def place(img, row, col, title):
            if len(img.shape) == 2:
                img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
            img = cv2.resize(img, (panel, panel))
            x = margin + col * (panel + margin)
            y = margin + row * (panel + margin)
            canvas[y:y+panel, x:x+panel] = img
            cv2.putText(canvas, title, (x+5, y+20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)

        # Original with gaze box
        orig = frame.copy()
        cx, cy = int(gaze_x * w), int(gaze_y * h)
        r = int(0.2 * min(w, h))
        cv2.rectangle(orig, (cx-r, cy-r), (cx+r, cy+r), (0, 255, 0), 2)
        cv2.circle(orig, (cx, cy), 5, (0, 0, 255), -1)

        place(orig, 0, 0, "Original + Gaze")
        place(hd, 0, 1, "HD (Fovea)")
        place(md, 0, 2, "MD (Parafovea)")

        # Composite with sampling points
        comp_vis = cv2.cvtColor(composite, cv2.COLOR_GRAY2BGR)
        comp_vis = cv2.resize(comp_vis, (panel, panel))
        scale = panel / 64

        points_local = sampler.sample(hd, 0.5, 0.5, 0.45)[0]
        r_max = max(p[2] for p in points_local) if points_local else 1
        for x, y, r in points_local:
            px, py = int(x * scale), int(y * scale)
            if r < r_max/3:
                color = (0, 255, 0)
            elif r < 2*r_max/3:
                color = (0, 255, 255)
            else:
                color = (0, 0, 255)
            cv2.circle(comp_vis, (px, py), 2, color, -1)

        x = margin + 0 * (panel + margin)
        y = margin + 1 * (panel + margin)
        canvas[y:y+panel, x:x+panel] = comp_vis
        cv2.putText(canvas, "Composite + Points", (x+5, y+20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)

        place(ld, 1, 1, "LD (Periphery)")

        # Spiral pattern demo
        demo = np.zeros((panel, panel, 3), dtype=np.uint8)
        demo[:] = 50
        demo_points = []
        for i in range(72):
            theta = i * sampler.GOLDEN_ANGLE
            r = (panel//2 - 10) * ((i / 71) ** 2)
            px = int(panel//2 + r * np.cos(theta))
            py = int(panel//2 + r * np.sin(theta))
            demo_points.append((px, py, r))

        r_max = max(p[2] for p in demo_points)
        for px, py, r in demo_points:
            size = int(2 + 6 * (r / r_max))
            if r < r_max/3:
                color = (0, 255, 0)
            elif r < 2*r_max/3:
                color = (0, 255, 255)
            else:
                color = (0, 0, 255)
            cv2.circle(demo, (px, py), size, color, -1)

        x = margin + 2 * (panel + margin)
        y = margin + 1 * (panel + margin)
        canvas[y:y+panel, x:x+panel] = demo
        cv2.putText(canvas, "Golden Spiral Pattern", (x+5, y+20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)

        out.write(canvas)
        frame_count += 1

        if frame_count % 100 == 0:
            print(f"  Processed: {frame_count}")

    cap.release()
    out.release()
    print(f"Output: {output_path} ({frame_count} frames)")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Retina Sampling Visualization')
    parser.add_argument('input', help='Input video path')
    parser.add_argument('-o', '--output', default='retina_output.mp4',
                       help='Output video path')
    parser.add_argument('-x', '--gaze-x', type=float, default=0.5,
                       help='Gaze X position (0-1)')
    parser.add_argument('-y', '--gaze-y', type=float, default=0.5,
                       help='Gaze Y position (0-1)')
    parser.add_argument('-m', '--max-frames', type=int, default=0,
                       help='Max frames (0=all)')

    args = parser.parse_args()

    process_video(args.input, args.output, args.gaze_x, args.gaze_y, args.max_frames)
