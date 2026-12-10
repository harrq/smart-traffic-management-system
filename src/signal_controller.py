import time

def allocate_signal(traffic_data, congested_road):

    signals = {}

    for road in traffic_data:

        if road == congested_road:
            signals[road] = "GREEN"
        else:
            signals[road] = "RED"

    return signals


def calculate_green_time(vehicle_count):

    time_per_vehicle = 2
    min_green_time = 10
    max_green_time = 60

    if vehicle_count == 0:
        return 0

    green_time = vehicle_count * time_per_vehicle

    if green_time < min_green_time:
        green_time = min_green_time

    elif green_time > max_green_time:
        green_time = max_green_time

    return green_time

def run_green_phase(traffic_data, road, green_time):

    for seconds in range(green_time, 0, -1):

        print(
            f"\r{road.upper()} | GREEN | "
            f"Time: {seconds:02d}s | "
            f"Vehicles: {traffic_data[road]}    ",
            end="",
            flush=True
        )

        time.sleep(1)

        elapsed_time = green_time - seconds + 1

        # Simulate one vehicle crossing every 2 seconds
        if elapsed_time % 2 == 0:

            if traffic_data[road] > 0:
                traffic_data[road] -= 1

    print()
    print("Remaining vehicles:", traffic_data[road])

def countdown(seconds, message):

    for remaining in range(seconds, 0, -1):

            print(
                f"\r{message} | {remaining:02d}s    ",
                end="",
                flush=True
            )

            time.sleep(1)
    print()


