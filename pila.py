import tkinter as tk
from tkinter import messagebox


class ParkingStack:
    def __init__(self):
        self._items = []

    def is_empty(self):
        return len(self._items) == 0

    def push(self, item):
        self._items.append(item)

    def pop(self):
        if self.is_empty():
            raise IndexError("Cannot pop from an empty stack")
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError("Cannot peek an empty stack")
        return self._items[-1]

    def size(self):
        return len(self._items)

    def contains(self, item_id):
        return any(car.plate == item_id for car in self._items)

    def as_list_top_first(self):
        return list(reversed(self._items))


class Car:
    def __init__(self, plate, owner):
        self.plate = plate
        self.owner = owner

    def __str__(self):
        return f"{self.plate} - {self.owner}"


class StackedParkingLot:
    def __init__(self, capacity):
        self.capacity = capacity
        self.slot = ParkingStack()

    def park(self, car):
        if self.slot.size() >= self.capacity:
            return False, f"Parking lot is FULL ({self.capacity} spaces). Cannot park {car.plate}."
        if self.slot.contains(car.plate):
            return False, f"Car {car.plate} is already parked."
        self.slot.push(car)
        return True, f"Car {car.plate} parked. {self.slot.size() - 1} car(s) in front of it."

    def retrieve(self, plate):
        if self.slot.is_empty():
            return False, "The parking lot is empty. Nothing to retrieve."

        if not self.slot.contains(plate):
            return False, f"Car {plate} was not found in the parking lot."

        temp = ParkingStack()
        moved_cars = 0
        found_car = None

        while not self.slot.is_empty():
            current = self.slot.pop()
            if current.plate == plate:
                found_car = current
                break
            temp.push(current)
            moved_cars += 1

        while not temp.is_empty():
            self.slot.push(temp.pop())

        return True, f"Car {found_car.plate} ({found_car.owner}) is leaving. {moved_cars} car(s) had to move out temporarily."


class ParkingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Stack Workshop - Stacked Parking Lot")
        self.root.geometry("420x520")
        self.root.resizable(False, False)

        self.capacity = 5
        self.parking = StackedParkingLot(self.capacity)

        title = tk.Label(root, text="Stacked Parking Lot", font=("Arial", 16, "bold"))
        title.pack(pady=10)

        subtitle = tk.Label(root, text=f"Single lane, capacity: {self.capacity} cars",
                             font=("Arial", 10), fg="gray")
        subtitle.pack()

        form_frame = tk.Frame(root)
        form_frame.pack(pady=15)

        tk.Label(form_frame, text="License plate:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.plate_entry = tk.Entry(form_frame, width=20)
        self.plate_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Owner name:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.owner_entry = tk.Entry(form_frame, width=20)
        self.owner_entry.grid(row=1, column=1, padx=5, pady=5)

        button_frame = tk.Frame(root)
        button_frame.pack(pady=5)

        park_btn = tk.Button(button_frame, text="Park Car", width=15,
                              command=self.park_car, bg="#4CAF50", fg="white")
        park_btn.grid(row=0, column=0, padx=5, pady=5)

        retrieve_btn = tk.Button(button_frame, text="Retrieve Car", width=15,
                                  command=self.retrieve_car, bg="#f44336", fg="white")
        retrieve_btn.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(root, text="Parking status (top = closest to exit)",
                 font=("Arial", 10, "bold")).pack(pady=(15, 5))

        self.status_box = tk.Listbox(root, width=45, height=10)
        self.status_box.pack(pady=5)

        self.occupancy_label = tk.Label(root, text="", font=("Arial", 10))
        self.occupancy_label.pack(pady=5)

        self.refresh_status()

    def park_car(self):
        plate = self.plate_entry.get().strip().upper()
        owner = self.owner_entry.get().strip()

        if not plate or not owner:
            messagebox.showwarning("Missing data", "Please enter both plate and owner name.")
            return

        success, message = self.parking.park(Car(plate, owner))
        self.plate_entry.delete(0, tk.END)
        self.owner_entry.delete(0, tk.END)
        self.refresh_status()

        if success:
            messagebox.showinfo("Parked", message)
        else:
            messagebox.showerror("Cannot park", message)

    def retrieve_car(self):
        plate = self.plate_entry.get().strip().upper()

        if not plate:
            messagebox.showwarning("Missing data", "Please enter the license plate to retrieve.")
            return

        success, message = self.parking.retrieve(plate)
        self.plate_entry.delete(0, tk.END)
        self.refresh_status()

        if success:
            messagebox.showinfo("Retrieved", message)
        else:
            messagebox.showerror("Cannot retrieve", message)

    def refresh_status(self):
        self.status_box.delete(0, tk.END)
        cars = self.parking.slot.as_list_top_first()

        if not cars:
            self.status_box.insert(tk.END, "(empty)")
        else:
            for index, car in enumerate(cars):
                label = "EXIT ->" if index == 0 else f"  {index + 1}."
                self.status_box.insert(tk.END, f"{label} {car}")

        self.occupancy_label.config(
            text=f"Occupied: {self.parking.slot.size()}/{self.capacity}"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = ParkingApp(root)
    root.mainloop()