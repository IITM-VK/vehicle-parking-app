import csv
import os
from datetime import datetime, timezone

def generate_parking_csv(reservations, user_id):
    # ISO UTC Timestamp
    timestamp = datetime.utcnow().replace(tzinfo=timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    filename = f"user_{user_id}_parking_{timestamp}.csv"
    filepath = os.path.join("/tmp", filename)

    with open(filepath, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["Reservation ID", "Lot Name", "Spot Number", "Start Time (UTC)", "End Time (UTC)", "Total Cost"])

        for r in reservations:
            writer.writerow([
                r.id,
                r.lot.name if r.lot else "",
                r.spot.spot_number if r.spot else "",
                r.start_time.strftime('%Y-%m-%d %H:%M'),  # still readable, but assume UTC
                r.end_time.strftime('%Y-%m-%d %H:%M'),
                r.total_cost
            ])

    return filepath
