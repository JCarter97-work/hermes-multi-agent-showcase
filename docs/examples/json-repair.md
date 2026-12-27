# Blender scene JSON: broken vs repaired

Schema: `templates/schemas/blender_scene.schema.json`. Ælfwyn may edit fields in that schema. Grok is for repair when the file is invalid.

Broken (missing `camera`, bad output):

```json
{
  "episode_id": "demo-001",
  "scene_id": "demo-map-board-wide",
  "blender_script": "public_demo_map_board.py",
  "output": "sample-frame.png"
}
```

Repaired (matches the public sample):

```json
{
  "episode_id": "demo-001",
  "scene_id": "demo-map-board-wide",
  "blender_script": "public_demo_map_board.py",
  "camera": { "name": "Cam_Wide", "lens_mm": 35 },
  "output": {
    "format": "png",
    "relpath": "docs/assets/sample-frame.png"
  }
}
```
