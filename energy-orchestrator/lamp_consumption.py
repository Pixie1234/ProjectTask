
from datetime import datetime
import random
import time


class SmartPlug:
    def __init__(self):
        self.normal_power = round(random.uniform(35, 45), 2)
        self.power_variation = 2.5
        self.startup_power = round(self.normal_power + random.uniform(3, 8), 2)
        self.first_reading = True

    def get_power(self):
        if self.first_reading:
            self.first_reading = False
            return self.startup_power

        low = max(0.0, self.normal_power - self.power_variation)
        high = self.normal_power + self.power_variation
        return round(random.uniform(low, high), 2)


def read_lamp_power(smart_plug):
    was_first_reading = smart_plug.first_reading
    power = smart_plug.get_power()
    timestamp = datetime.now()

    print(f"Time: {timestamp}")
    if was_first_reading:
        print(f"Startup lamp power: {power} W")
    else:
        print(f"Current lamp power: {power} W")

    return power, timestamp


def calculate_energy(power, elapsed_seconds):
    # Convert elapsed time from seconds to hours and calculate Wh.
    elapsed_hours = elapsed_seconds / 3600
    return power * elapsed_hours


if __name__ == "__main__":
    plug = SmartPlug()

    total_energy_wh = 0.0
    previous_power = None
    previous_time = None

    while True:
        current_power, current_time = read_lamp_power(plug)

        if previous_power is not None:
            elapsed_seconds = (current_time - previous_time).total_seconds()

            energy = calculate_energy(previous_power, elapsed_seconds)

            total_energy_wh += energy

            print(f"Energy in this interval: {energy:.6f} Wh")
            print(f"Total lamp energy: {total_energy_wh:.6f} Wh")

        previous_power = current_power
        previous_time = current_time

        print("--------------------------------")

        time.sleep(5)
