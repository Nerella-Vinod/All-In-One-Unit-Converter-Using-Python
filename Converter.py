import tkinter as tk
from tkinter import ttk, messagebox
import requests

# Exchange Rate API 

CURRENCY_CODES = ["USD", "EUR", "INR", "GBP", "JPY", "AUD", "CAD", "CHF", "CNY", "NZD"]

def fetch_exchange_rates(base='USD'):
    """
    Fetch currency rates from Frankfurter API (no API key required).
    """
    try:
        url = f"https://api.frankfurter.app/latest?base={base}"
        res = requests.get(url)
        data = res.json()
        return data['rates']  # rates is a dict: {'EUR': val, ...}
    except Exception as e:
        messagebox.showerror("Currency API Error", f"Error fetching currency rates:\n{e}")
        return {}

def convert_currency(amount, from_curr, to_curr, rates):
    """
    Convert amount from one currency to another using rates dictionary.
    """
    if from_curr == to_curr:
        return amount
    if from_curr != "EUR":
        # Convert from from_curr → EUR → to_curr
        inverse_rates = fetch_exchange_rates(base=from_curr)
        if to_curr in inverse_rates:
            return amount * inverse_rates[to_curr]
        else:
            return None
    else:
        if to_curr in rates:
            return amount * rates[to_curr]
        else:
            return None


# Conversion mappings: units, factors, and logic (uses direct conversion or functions as needed)
UNIT_CATEGORIES = {
    "Length": {
        "units": ["Meter", "Kilometer", "Centimeter", "Millimeter", "Mile", "Yard", "Foot", "Inch"],
        "factors": {
            ("Meter", "Kilometer"): lambda x: x / 1000,
            ("Meter", "Centimeter"): lambda x: x * 100,
            ("Meter", "Millimeter"): lambda x: x * 1000,
            ("Meter", "Mile"): lambda x: x / 1609.34,
            ("Meter", "Yard"): lambda x: x * 1.09361,
            ("Meter", "Foot"): lambda x: x * 3.28084,
            ("Meter", "Inch"): lambda x: x * 39.3701
        }
    },
    "Weight": {
        "units": ["Kilogram", "Gram", "Pound", "Ounce"],
        "factors": {
            ("Kilogram", "Gram"): lambda x: x * 1000,
            ("Kilogram", "Pound"): lambda x: x * 2.20462,
            ("Kilogram", "Ounce"): lambda x: x * 35.274
        }
    },
    "Temperature": {
        "units": ["Celsius", "Fahrenheit", "Kelvin"],
        "factors": {
            ("Celsius", "Fahrenheit"): lambda c: (c * 9/5) + 32,
            ("Celsius", "Kelvin"): lambda c: c + 273.15,
            ("Fahrenheit", "Celsius"): lambda f: (f - 32) * 5/9,
            ("Fahrenheit", "Kelvin"): lambda f: (f - 32) * 5/9 + 273.15,
            ("Kelvin", "Celsius"): lambda k: k - 273.15,
            ("Kelvin", "Fahrenheit"): lambda k: (k - 273.15) * 9/5 + 32
        }
    },
    "Area": {
        "units": ["Square Meter", "Square Kilometer", "Acre", "Hectare", "Square Mile"],
        "factors": {
            ("Square Meter", "Square Kilometer"): lambda x: x / 1_000_000,
            ("Square Meter", "Acre"): lambda x: x / 4046.86,
            ("Square Meter", "Hectare"): lambda x: x / 10_000,
            ("Square Meter", "Square Mile"): lambda x: x / 2_589_988.11
        }
    },
    "Volume": {
        "units": ["Liter", "Milliliter", "Cubic Meter", "Gallon"],
        "factors": {
            ("Liter", "Milliliter"): lambda x: x * 1000,
            ("Liter", "Cubic Meter"): lambda x: x / 1000,
            ("Liter", "Gallon"): lambda x: x / 3.78541
        }
    },
    "Time": {
        "units": ["Second", "Year", "Week", "Day", "Hour", "Minute", "Millisecond", "Microsecond", "Nanosecond"],
        "factors": {
            ("Second", "Millisecond"): lambda x: x * 1000,
            ("Second", "Microsecond"): lambda x: x * 1_000_000,
            ("Second", "Nanosecond"): lambda x: x * 1_000_000_000,
            ("Second", "Minute"): lambda x: x / 60,
            ("Second", "Hour"): lambda x: x / 3600,
            ("Second", "Day"): lambda x: x / 86400,
            ("Second", "Week"): lambda x: x / 604800,
            ("Second", "Year"): lambda x: x / 31_557_600
        }
    },
    "Speed": {
        "units": ["Kilometer/Hour", "Meter/Second", "Mile/Hour", "Foot/Second"],
        "factors": {
            ("Meter/Second", "Kilometer/Hour"): lambda x: x * 3.6,
            ("Meter/Second", "Mile/Hour"): lambda x: x * 2.23694,
            ("Meter/Second", "Foot/Second"): lambda x: x * 3.28084
        }
    },
    "Pressure": {
        "units": ["Pascal", "Atmosphere", "Bar", "Torr"],
        "factors": {
            ("Pascal", "Atmosphere"): lambda x: x / 101325,
            ("Pascal", "Bar"): lambda x: x / 100000,
            ("Pascal", "Torr"): lambda x: x / 133.322368
        }
    },
    "Power": {
        "units": ["Watt", "Kilowatt", "Horse-Power"],
        "factors": {
            ("Watt", "Kilowatt"): lambda x: x / 1000,
            ("Watt", "Horse-Power"): lambda x: x / 745.7
        }
    },
    "Energy": {
        "units": ["Calorie", "Joule", "Foot-Pound"],
        "factors": {
            ("Joule", "Calorie"): lambda x: x / 4.184,
            ("Joule", "Foot-Pound"): lambda x: x / 1.35582
        }
    },
    "Data": {
        "units": ["Byte", "Bits", "Kilobyte", "Megabyte", "Gigabyte", "Terabyte", "Petabyte"],
        "factors": {
            ("Byte", "Bit"): lambda x: x * 8,
            ("Byte", "Kilobyte"): lambda x: x / 1024,
            ("Byte", "Megabyte"): lambda x: x / (1024 ** 2),
            ("Byte", "Gigabyte"): lambda x: x / (1024 ** 3),
            ("Byte", "Terabyte"): lambda x: x / (1024 ** 4),
            ("Byte", "Petabyte"): lambda x: x / (1024 ** 5)
        }
    }
}

# Conversion Logic 

def convert_units(category, val, from_unit, to_unit):
    if from_unit == to_unit:
        return val
    units = UNIT_CATEGORIES[category]["units"]
    factors = UNIT_CATEGORIES[category]["factors"]
    base = units[0]
    if (from_unit, to_unit) in factors:
        return factors[(from_unit, to_unit)](val)
    elif (to_unit, from_unit) in factors:
        return 1 / factors[(to_unit, from_unit)](val)
    if from_unit == base:
        res_in_base = val
    elif (from_unit, base) in factors:
        res_in_base = factors[(from_unit, base)](val)
    elif (base, from_unit) in factors:
        res_in_base = 1 / factors[(base, from_unit)](val)
    else:
        return "Invalid conversion"
    if to_unit == base:
        return res_in_base
    elif (base, to_unit) in factors:
        return factors[(base, to_unit)](res_in_base)
    elif (to_unit, base) in factors:
        return 1 / factors[(to_unit, base)](res_in_base)
    return "Conversion not supported"

def update_units(event=None):
    cat = category_var.get()
    if cat == "Currency":
        units = CURRENCY_CODES
    else:
        units = UNIT_CATEGORIES[cat]["units"]
    from_unit_combo["values"] = units
    to_unit_combo["values"] = units
    from_unit_combo.set(units[0])
    to_unit_combo.set(units[1] if len(units) > 1 else units[0])

def convert():
    try:
        val = float(value_entry.get())
        cat = category_var.get()
        from_unit = from_unit_var.get()
        to_unit = to_unit_var.get()
        if cat == "Currency":
            rates = fetch_exchange_rates(base="EUR")  # Frankfurter uses EUR base
            converted = convert_currency(val, from_unit, to_unit, rates)
        else:
            converted = convert_units(cat, val, from_unit, to_unit)
        result_var.set(f"{val} {from_unit} = {converted:.5g} {to_unit}")
    except Exception as e:
        messagebox.showerror("Error", f"Conversion failed:\n{e}")

# GUI Setup 

root = tk.Tk()
root.title("All-In-One Unit Converter")
root.geometry("400x350")

tk.Label(root, text="Unit Converter Calculator", font=("Lucida Calligraphy", 18, "bold")).pack(pady=10)

category_var = tk.StringVar()
category_combo = ttk.Combobox(root, textvariable=category_var, values=list(UNIT_CATEGORIES.keys()) + ["Currency"], state="readonly")
category_combo.pack()

from_unit_var = tk.StringVar()
from_unit_combo = ttk.Combobox(root, textvariable=from_unit_var, state="readonly")
from_unit_combo.pack(pady=5)

to_unit_var = tk.StringVar()
to_unit_combo = ttk.Combobox(root, textvariable=to_unit_var, state="readonly")
to_unit_combo.pack(pady=5)

value_entry = ttk.Entry(root)
value_entry.pack(pady=5)
value_entry.insert(0, "1")

result_var = tk.StringVar()
tk.Label(root, textvariable=result_var, font=("Lucida Calligraphy", 14)).pack(pady=10)


ttk.Button(root, text="Convert", command=convert).pack(pady=10)

category_combo.bind("<<ComboboxSelected>>", update_units)

category_combo.current(0)
update_units()

root.mainloop()
