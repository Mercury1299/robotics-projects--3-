# Models Directory

Place your YOLOv8 model files here before running the system.

## Required Files

| File | Size | Download |
|------|------|----------|
| `yolov8n.pt` | ~6 MB | Auto-downloaded by ultralytics on first run |
| `yolov8n-pose.pt` | ~6 MB | Auto-downloaded by ultralytics on first run |

## Auto-Download
The `ultralytics` library will automatically download these files
the first time you run `src/main.py` if they are not present.

Requires internet connection on first run only.

## Custom Training (Optional)
To train a bovine-specific pose model:
```bash
# Collect cattle images and annotate with CVAT or Roboflow
# Then fine-tune:
from ultralytics import YOLO
model = YOLO("yolov8n-pose.pt")
model.train(data="cattle_pose.yaml", epochs=50, imgsz=640)
```
