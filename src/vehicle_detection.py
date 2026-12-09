from ultralytics import YOLO

model = YOLO("yolo11n.pt")

print("Model loaded successfully!")

print("Model task:", model.task)

print("Device:", model.device)

print("Total classes:", len(model.names))

print("Class names:",dict(list(model.names.items())[:10]))

vehicle_classes = [1, 2, 3, ,5,7]

for class_id in vehicle_classes:
    print(class_id, model.names[class_id])