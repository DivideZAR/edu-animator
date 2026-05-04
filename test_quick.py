"""Quick test — render first 5 seconds of animation."""
import sys, os
sys.path.insert(0, "/home/divide/edu-animator")
import yaml
from core.renderer import Renderer

with open("/home/divide/edu-animator/config.yaml") as f:
    config = yaml.safe_load(f)

# Override to only render 5 seconds
config["duration"] = 5
config["output_video"] = "output/test_5s.mp4"

renderer = Renderer(config)
renderer.render_all(config["output_video"])
print("Test passed!")
