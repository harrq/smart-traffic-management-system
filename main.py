from src.vehicle_detection import detect_vehicles
from src.vehicle_counting import count_vehicles
from src.congestion_analysis import analyze_congestion

from src.signal_controller import (
    allocate_signal,
    calculate_green_time,
    run_green_phase,
    countdown
)

def main():

    roads = {
        "road1": "data/images/road1.png",
        "road2": "data/images/road2.png",
        "road3": "data/images/road3.png",
        "road4": "data/images/road4.png"
    }

    traffic_data = {}

    # STEP 1: Initial vehicle detection and counting

    for road, image_path in roads.items():

        result = detect_vehicles(image_path)

        category_count, total = count_vehicles(result)

        traffic_data[road] = total

        print(f"\n--- {road.upper()} TRAFFIC ANALYSIS ---")

        print("Bicycles:", category_count["bicycle"])
        print("Cars:", category_count["car"])
        print("Motorcycles:", category_count["motorcycle"])
        print("Buses:", category_count["bus"])
        print("Trucks:", category_count["truck"])

        print("Total vehicles:", total)

    print("\n--- INITIAL TRAFFIC DATA ---")
    print(traffic_data)

    cycle = 1

    # STEP 2: Continuous traffic management

    try:

        while True:

            # Analyze current congestion
            congested_road, max_vehicles = analyze_congestion(
                traffic_data
            )

            # Stop if no vehicles remain
            if congested_road is None:
                print("\nAll vehicles have been cleared.")
                break

            print(f"\n--- SIGNAL CYCLE {cycle} ---")

            # Allocate signals
            signals = allocate_signal(
                traffic_data,
                congested_road
            )

            for road, signal in signals.items():
                print(f"{road.upper()}: {signal}")

            # Calculate green signal duration
            green_time = calculate_green_time(max_vehicles)

            print("Selected road:", congested_road)
            print("Green duration:", green_time, "seconds")

            # Run green signal and update vehicle count
            run_green_phase(
                traffic_data,
                congested_road,
                green_time
            )

            # Yellow signal
            signals[congested_road] = "YELLOW"

            countdown(
                3,
                f"{congested_road.upper()} | YELLOW"
            )

            # All roads red
            signals = allocate_signal(traffic_data, None)

            countdown(2, "ALL ROADS RED")

            # Display updated traffic conditions
            print("\n--- UPDATED TRAFFIC DATA ---")
            print(traffic_data)

            cycle += 1

    except KeyboardInterrupt:

        print("\nSimulation stopped by user.")

    finally:

        signals = allocate_signal(traffic_data, None)

        print("\n--- FINAL SIGNAL STATUS ---")

        for road, signal in signals.items():
            print(f"{road.upper()}: {signal}")

if __name__ == "__main__":
    main()