# Blender scene JSON: broken vs repaired

Schema: `templates/schemas/blender_scene.schema.json`. Ælfwyn may edit fields in that schema. Grok is for repair when the file is invalid.

Broken (missing `camera`, bad output):

```json
{
  "episode_id": "ep-001",
  "scene_id": "demo-map-board-wide",
  "blender_script": "public_demo_map_board.py",
  "output": "sample-frame.png"
}
```

Repaired (matches the public sample `docs/assets/sample-episode.json`; the output goes to `sample-board.png` so the Lindisfarne still is not overwritten):

```json
{
  "episode_id": "ep-001",
  "scene_id": "demo-map-board-wide",
  "blender_script": "public_demo_map_board.py",
  "camera": { "name": "Cam_Wide", "lens_mm": 35 },
  "output": {
    "format": "png",
    "relpath": "docs/assets/sample-board.png"
  }
}
```
