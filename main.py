from src.vehicle_detection import detect_vehicles
from src.vehicle_counting import count_vehicles


def main():

    image_path = "data/images/road1.jpg"

    # Step 1: Detect vehicles
    result = detect_vehicles(image_path)

    # Step 2: Count vehicles
    category_count, total = count_vehicles(result)

      # Step 3: Display results
    print("\n--- ROAD 1 TRAFFIC ANALYSIS ---")

    print("Bicycles:", category_count["bicycle"])
    print("Cars:", category_count["car"])
    print("Motorcycles:", category_count["motorcycle"])
    print("Buses:", category_count["bus"])
    print("Trucks:", category_count["truck"])
    print("Total vehicles:", total)

    # Display detected image
    result.show()


if __name__ == "__main__":
    main()