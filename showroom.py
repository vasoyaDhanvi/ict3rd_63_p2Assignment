# -*- coding: utf-8 -*-
"""
Created on Sun Sep 14 19:58:20 2025

@author: gopi
"""

"""
Car Showroom Management System
- OOP: inheritance (Vehicle -> Car), encapsulation (private attributes + properties)
- Exception handling: custom exceptions for salary restriction and missing car
- Menu-driven console UI, inventory persists to inventory.json
"""

import json
from typing import List

# -----------------------------
# Custom Exceptions
# -----------------------------
class InsufficientSalaryError(Exception):
    """Raised when user's salary < ₹1,00,000 and they request car details."""
    pass

class CarNotFoundError(Exception):
    """Raised when a car with requested model is not found in inventory."""
    pass

# -----------------------------
# OOP classes
# -----------------------------
class Vehicle:
    """Base class demonstrating inheritance."""
    def __init__(self, brand: str, model: str):
        self._brand = brand
        self._model = model

    @property
    def brand(self):
        return self._brand

    @property
    def model(self):
        return self._model

class Car(Vehicle):
    """Car class extends Vehicle. Encapsulates attributes with properties."""
    def __init__(self, brand, model, price, fuel_type, transmission, color, features=None):
        super().__init__(brand, model)
        self._price = float(price)
        self._fuel_type = fuel_type
        self._transmission = transmission
        self._color = color
        self._features = list(features) if features else []

    # Encapsulated access to price
    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        v = float(value)
        if v <= 0:
            raise ValueError("Price must be positive.")
        self._price = v

    @property
    def fuel_type(self):
        return self._fuel_type

    @property
    def transmission(self):
        return self._transmission

    @property
    def color(self):
        return self._color

    @property
    def features(self):
        return list(self._features)

    def summary(self):
        """Short single-line summary shown in inventory list."""
        return f"{self.brand} {self.model} - ₹{int(self.price):,}"

    def details(self):
        """Full details string."""
        feats = ", ".join(self._features) if self._features else "N/A"
        return (
            f"Brand: {self.brand}\n"
            f"Model: {self.model}\n"
            f"Price: ₹{int(self.price):,}\n"
            f"Fuel type: {self.fuel_type}\n"
            f"Transmission: {self.transmission}\n"
            f"Color: {self.color}\n"
            f"Features: {feats}\n"
        )

    def to_dict(self):
        return {
            "brand": self.brand,
            "model": self.model,
            "price": self.price,
            "fuel_type": self.fuel_type,
            "transmission": self.transmission,
            "color": self.color,
            "features": self._features
        }

    @staticmethod
    def from_dict(d):
        return Car(d["brand"], d["model"], d["price"], d["fuel_type"], d["transmission"], d["color"], d.get("features", []))

# -----------------------------
# Showroom management
# -----------------------------
class Showroom:
    def __init__(self, inventory_file="inventory.json"):
        self.inventory_file = inventory_file
        self.inventory: List[Car] = []
        self.load_inventory()

    def load_inventory(self):
        try:
            with open(self.inventory_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.inventory = [Car.from_dict(item) for item in data]
        except (FileNotFoundError, json.JSONDecodeError):
            # create a sample inventory if file missing/corrupt
            self.inventory = self._sample_inventory()
            self.save_inventory()

    def save_inventory(self):
        with open(self.inventory_file, "w", encoding="utf-8") as f:
            json.dump([c.to_dict() for c in self.inventory], f, indent=2)

    def _sample_inventory(self):
        return [
            Car("Maruti", "Swift", 700000, "Petrol", "Manual", "White", ["AC", "Airbags"]),
            Car("Hyundai", "Verna", 1200000, "Diesel", "Automatic", "Blue", ["GPS", "Sunroof"]),
            Car("Tata", "Nexon", 900000, "Petrol", "Manual", "Red", ["ABS", "Cruise Control"])
        ]

    def list_available(self):
        return [c.summary() for c in self.inventory]

    def find_car(self, model: str) -> Car:
        model = model.strip().lower()
        for c in self.inventory:
            if c.model.strip().lower() == model:
                return c
        raise CarNotFoundError(f"No car found with model '{model}'.")

    def add_car(self, car: Car):
        # Prevent duplicate model names
        try:
            _ = self.find_car(car.model)
            raise ValueError(f"Car with model '{car.model}' already exists.")
        except CarNotFoundError:
            self.inventory.append(car)
            self.save_inventory()

    def remove_car_by_model(self, model: str) -> Car:
        car = self.find_car(model)
        self.inventory.remove(car)
        self.save_inventory()
        return car

    def get_details(self, model: str, salary: float) -> str:
        # Salary-based access control: if salary < 100000, raise exception
        if salary < 100000:
            raise InsufficientSalaryError("Access denied: salary less than ₹1,00,000.")
        car = self.find_car(model)
        return car.details()

# -----------------------------
# Helpers and UI
# -----------------------------
def read_float(prompt: str) -> float:
    while True:
        s = input(prompt).strip()
        try:
            return float(s)
        except ValueError:
            print("Please enter a valid number (e.g., 120000).")

def main():
    showroom = Showroom()
    print("=== Car Showroom Management System ===")

    while True:
        print("\nMenu:")
        print("1. View Available Cars")
        print("2. Display Car Details")
        print("3. Sell a Car (remove from inventory)")
        print("4. Buy a Car (add to inventory)")
        print("5. Exit")

        choice = input("Choose option (1-5): ").strip()

        if choice == "1":
            cars = showroom.list_available()
            if not cars:
                print("No cars currently available.")
            else:
                print("\nAvailable cars:")
                for i, s in enumerate(cars, 1):
                    print(f"{i}. {s}")

        elif choice == "2":
            model = input("Enter model name to view details: ").strip()
            salary = read_float("Enter your salary in ₹ (numeric): ")
            try:
                details = showroom.get_details(model, salary)
                print("\nCar Details:")
                print(details)
            except InsufficientSalaryError as e:
                print("Access denied:", e)
            except CarNotFoundError as e:
                print("Error:", e)

        elif choice == "3":
            model = input("Enter model name to sell/remove: ").strip()
            confirm = input(f"Confirm removal of '{model}'? (y/n): ").strip().lower()
            if confirm == "y":
                try:
                    removed = showroom.remove_car_by_model(model)
                    print(f"Removed from inventory: {removed.summary()}")
                except CarNotFoundError as e:
                    print("Error:", e)
            else:
                print("Removal cancelled.")

        elif choice == "4":
            print("Enter new car details:")
            brand = input("Brand: ").strip()
            model = input("Model: ").strip()
            price = read_float("Price (₹): ")
            fuel = input("Fuel type: ").strip()
            trans = input("Transmission: ").strip()
            color = input("Color: ").strip()
            features_in = input("Features (comma-separated, optional): ").strip()
            features = [f.strip() for f in features_in.split(",") if f.strip()]
            try:
                new_car = Car(brand, model, price, fuel, trans, color, features)
                showroom.add_car(new_car)
                print("Car added successfully.")
            except ValueError as e:
                print("Error adding car:", e)

        elif choice == "5":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please choose a number between 1 and 5.")

if __name__ == "__main__":
    main()
