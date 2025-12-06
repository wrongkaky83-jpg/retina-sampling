# Retina Sampling

Golden Spiral Fovea Simulation - Simulates biological retina sampling pattern.

## Why Retina Sampling?

Human vision doesn't sample the world uniformly. The retina has:
- **Fovea** (center): Extremely dense photoreceptors for sharp vision
- **Parafovea**: Medium density for contextual awareness
- **Periphery**: Sparse receptors for motion detection

This project simulates this biologically-inspired sampling pattern using the golden spiral.

![Comparison](images/comparison.png)

**Left**: Traditional uniform grid sampling (81 points, equal spacing)
**Right**: Retina-inspired golden spiral sampling (72 points, dense center)

## Golden Spiral Pattern

The sampling uses a Fermat spiral based on the golden angle (~137.5°), the same pattern found in sunflower seeds and pinecones - nature's optimal space-filling solution.

![Spiral Pattern](images/spiral_pattern.png)

- **Green (Fovea)**: High-resolution center zone - smallest points, densest sampling
- **Yellow (Parafovea)**: Medium-resolution transition zone
- **Red (Periphery)**: Low-resolution outer zone - largest points, sparsest sampling

## 3-Layer Clarity System

Each zone samples from a different clarity layer, simulating how our visual acuity decreases from center to periphery:

![Clarity Layers](images/clarity_layers.png)

| Layer | Zone | Processing |
|-------|------|------------|
| HD | Fovea | Full resolution (original) |
| MD | Parafovea | 4x downsampled + light blur |
| LD | Periphery | 8x downsampled + strong blur |

## Quick Start

```bash
# Install dependencies
pip install numpy opencv-python

# Process a video
python retina_sampler.py your_video.mp4 -o output.mp4
```

## Usage

```bash
# Basic usage (gaze at center)
python retina_sampler.py input.mp4

# Custom gaze position
python retina_sampler.py input.mp4 -x 0.3 -y 0.6

# Limit frames for quick test
python retina_sampler.py input.mp4 -m 500 -o demo.mp4
```

### Command Line Options

| Option | Description |
|--------|-------------|
| `-o, --output` | Output video path (default: retina_output.mp4) |
| `-x, --gaze-x` | Gaze X position, 0-1 (default: 0.5 = center) |
| `-y, --gaze-y` | Gaze Y position, 0-1 (default: 0.5 = center) |
| `-m, --max-frames` | Max frames to process (0 = all) |

## Python API

```python
from retina_sampler import RetinaSampler

# Create sampler
sampler = RetinaSampler(num_points=72, power=2.0)

# Sample an image
points, hd, md, ld = sampler.sample(image, center_x=0.5, center_y=0.5)

# Create composite view (like human vision)
composite = sampler.create_composite(hd, md, ld)

# Visualize sampling points on image
vis = sampler.visualize_points(image, points)
```

## Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `num_points` | 72 | Number of sampling points |
| `power` | 2.0 | Density control (higher = more center-focused) |
| `radius` | 0.4 | Sampling radius (0-1, ratio of image size) |

## Mathematical Background

The golden spiral uses:
```
angle[i] = i * golden_angle
radius[i] = r_max * (i / n) ^ power

where golden_angle = π(3 - √5) ≈ 137.5°
```

This creates the mathematically optimal distribution for sampling a circular area with varying density.

## Output Visualization

The output video shows 6 panels:

```
[Original+Gaze] [HD Layer]      [MD Layer]
[Composite]     [LD Layer]      [Spiral Demo]
```

## Applications

- **Computer Vision**: Efficient image sampling for attention models
- **Robotics**: Foveated vision systems
- **VR/AR**: Foveated rendering optimization
- **Neuroscience**: Visual perception simulation

## License

MIT License

## References

- Fermat's spiral and phyllotaxis in nature
- Human retina photoreceptor distribution
- Foveated imaging systems
