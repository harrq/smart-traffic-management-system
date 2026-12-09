def allocate_signal(traffic_data, congested_road):

    signals = {}

    for road in traffic_data:

        if road == congested_road:
            signals[road] = "GREEN"
        else:
            signals[road] = "RED"

    return signals