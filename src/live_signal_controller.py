from src.congestion_analysis import analyze_congestion
from src.signal_controller import (
    allocate_signal,
    calculate_green_time
)


def live_countdown(
    duration, road, phase,
    signal_state, lock, stop_event
):

    for seconds in range(duration, 0, -1):

        # Update shared signal state
        with lock:
            signal_state["active_road"] = road
            signal_state["phase"] = phase
            signal_state["remaining"] = seconds

        if stop_event.wait(1):
            return False

    return True


def live_signal_control(
    shared_data, signal_state, lock, stop_event
):

    previous_road = None

    try:

        while not stop_event.is_set():

            with lock:
                traffic_data = shared_data.copy()

            eligible_roads = {}

            for road, count in traffic_data.items():

                if road != previous_road and count > 0:
                    eligible_roads[road] = count

            if not eligible_roads:
                eligible_roads = traffic_data

            selected_road, vehicle_count = analyze_congestion(
                eligible_roads
            )

            if selected_road is None:
                stop_event.wait(0.5)
                continue

            green_time = calculate_green_time(vehicle_count)

            signals = allocate_signal(
                traffic_data, selected_road
            )

            print("\n--- LIVE TRAFFIC DATA ---")
            print(traffic_data)

            for road, signal in signals.items():
                print(f"{road.upper()}: {signal}")

            print("Green duration:", green_time)

            # Green phase
            if not live_countdown(
                green_time, selected_road, "GREEN",
                signal_state, lock, stop_event
            ):
                break

            # Yellow phase
            if not live_countdown(
                3, selected_road, "YELLOW",
                signal_state, lock, stop_event
            ):
                break

            # All-red phase
            if not live_countdown(
                2, None, "RED",
                signal_state, lock, stop_event
            ):
                break

            previous_road = selected_road

    finally:

        with lock:
            signal_state["active_road"] = None
            signal_state["phase"] = "RED"
            signal_state["remaining"] = 0

        stop_event.set()

        print("\nSignal controller stopped.")