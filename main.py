from src.vehicle_detection import detect_vehicles
from src.vehicle_counting import count_vehicles
from src.signal_controller import allocate_signal
from src.congestion_analysis import analyze_congestion
def main():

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
        print(f"\n--- {road.upper()} TRAFFIC ANALYSIS ---")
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


    congested_road, max_vehicles=analyze_congestion(traffic_data)

    
    print("\n--- CONGESTION ANALYSIS ---")
    if congested_road is None:
        print("No vehicles detected.")
    else:
        print("Most congested road:", congested_road)
        print("Maximum vehicles:", max_vehicles)



    signals = allocate_signal(traffic_data, congested_road)
    print("\n--- TRAFFIC SIGNAL STATUS ---")

    for road, signal in signals.items():
     print(f"{road.upper()}: {signal}")
    


if __name__ == "__main__":
    main()