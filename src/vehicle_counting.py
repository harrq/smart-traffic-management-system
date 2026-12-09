from collections import Counter


def count_vehicles(result):

    class_ids = result.boxes.cls.tolist()

    vehicle_names = []

    for class_id in class_ids:
        name = result.names[int(class_id)]
        vehicle_names.append(name)

    vehicle_count = Counter(vehicle_names)

    total_vehicles = len(vehicle_names)

    return vehicle_count, total_vehicles