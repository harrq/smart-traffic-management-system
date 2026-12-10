from src.congestion_analysis import analyze_congestion
from src.signal_controller import calculate_green_time


def build_signal_schedule(traffic_data):

    remaining_roads = traffic_data.copy()

    schedule = []

    while True:

        road, count = analyze_congestion(
            remaining_roads
        )

        if road is None:
            break

        green_time = calculate_green_time(count)

        # Green phase
        schedule.append({
            "road": road,
            "phase": "GREEN",
            "duration": green_time
        })

        # Yellow phase
        schedule.append({
            "road": road,
            "phase": "YELLOW",
            "duration": 3
        })

        # All-red phase
        schedule.append({
            "road": None,
            "phase": "RED",
            "duration": 2
        })

        # Remove the completed road
        remaining_roads.pop(road)

    return schedule