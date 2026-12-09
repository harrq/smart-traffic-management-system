from ultralytics import YOLO

model = YOLO("yolo11n.pt")

VEHICLE_CLASSES = [1, 2, 3, 5, 7]


def detect_vehicles(image_path):
    results = model.predict(
        source=image_path,
        device="cpu",
        conf=0.5,
        classes=VEHICLE_CLASSES,
        verbose=False
    )

    return results[0]