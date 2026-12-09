from ultralytics import YOLO
from collections import Counter

model = YOLO("yolo11n.pt")

vehicle_classes = [1, 2, 3, 5, 7]

results = model.predict(
    source="data/images/road1.jpg",
    device="cpu",
    show=True,
    conf=0.5,
    classes=vehicle_classes
)

# Extract class IDs
class_ids = results[0].boxes.cls.tolist()

# Convert class IDs into vehicle names
vehicle_names = []

for class_id in class_ids:
    name = model.names[int(class_id)]
    vehicle_names.append(name)

# Count each vehicle category
vehicle_count = Counter(vehicle_names)

print("\n--- ROAD 1 TRAFFIC ANALYSIS ---")

for class_id in vehicle_classes:
    name = model.names[class_id]
    print(f"{name.capitalize()}: {vehicle_count[name]}")

print("Total vehicles:", len(vehicle_names))
print("Total vehicles:", (vehicle_names))