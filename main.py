from src.vehicle_detection import detect_vehicles
from src.vehicle_counting import count_vehicles


def main():

    image_path = "data/images/road1.jpg"
    roads = {
        "road1": "data/images/road1.png",
        "road2": "data/images/road2.png",
        "road3": "data/images/road3.png",
        "road4": "data/images/road4.png"
    }
    traffic_data = {}
    for road, image_path in roads.items():



        # Step 1: Detect vehicles
        result = detect_vehicles(image_path)

        # Step 2: Count vehicles
        category_count, total = count_vehicles(result)
        # Store total vehicle count
        traffic_data[road] = total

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


    print("\n--- COMPLETE TRAFFIC DATA ---")
    print(traffic_data)


if __name__ == "__main__":
    main()