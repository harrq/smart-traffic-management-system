def analyze_congestion(traffic_data):

    max_vehicles = 0
    congested_road = None

    for road, count in traffic_data.items():

        if count > max_vehicles:
            max_vehicles = count
            congested_road = road

    return congested_road, max_vehicles