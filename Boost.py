import tkinter as tk
# `tkinter` is Python's standard GUI toolkit. We import it as the common alias `tk` so
# we can refer to top-level tkinter symbols (like `Tk`) with the `tk.` prefix.
from tkinter import ttk, messagebox
# `ttk` supplies themed widgets (nicer looking on modern platforms);
# `messagebox` is a small utility for showing error/info dialogs.

#!/usr/bin/env python3
"""
Boost.py - Simple Boost Converter calculator UI using tkinter.

This module builds a small GUI to compute a few basic boost-converter
design values from user inputs:
- Vin: input voltage (V)
- Vout: desired output voltage (V)
- Iout: output current (A)
- f: switching frequency (Hz)
- k: inductor ripple fraction (dimensionless, e.g. 0.3 means 30% of Iout)
- dv: allowed output voltage ripple fraction (dimensionless)

It computes:
- D: ideal duty cycle for a boost converter: D = 1 - Vin/Vout
- ΔI: inductor ripple current (A) = k * Iout
- L: required inductance (H) using L = (Vin * D) / (ΔI * f)
- ΔV: allowed voltage ripple (V) = dv * Vout
- C: approximate output capacitance (F) using C = (Iout * D) / (f * ΔV)

The UI displays the numeric results in (µH, µF, A, V).
"""


def calculate():
    """Read inputs from the GUI, validate them, perform calculations,
    and display results.

    The function is connected to the "Calculate" button and will be executed
    when the user clicks it.
    """
    # Convert the text from each Entry widget to float. The `.get()` method
    # returns a string, so we explicitly cast to `float`. Wrap in try/except to
    # handle non-numeric input and show an error dialog.
    try:
        Vin = float(ent_vin.get())
        Vout = float(ent_vout.get())
        Iout = float(ent_iout.get())
        f_sw = float(ent_f.get())
        k_ripple = float(ent_k.get())
        dv_frac = float(ent_dv.get())
    except ValueError:
        # If any conversion fails, inform the user and abort calculation.
        messagebox.showerror("Input error", "Please enter valid numeric values.")
        return

    # Basic validation: physical quantities must be positive. If not, show an error.
    if Vin <= 0 or Vout <= 0 or Iout <= 0 or f_sw <= 0:
        messagebox.showerror("Input error", "All values must be positive.")
        return

    # Topology constraint for boost converter: output must be greater than input.
    if Vout <= Vin:
        messagebox.showerror("Topology error", "For a boost converter Vout should be > Vin.")
        return

    # --- Calculations ---
    # Ideal duty cycle for a boost converter (continuous-time, lossless):
    # D = 1 - Vin/Vout
    # This assumes an ideal converter (no drops across switch/diode, etc.).
    D = 1.0 - Vin / Vout

    # Inductor ripple current (peak-to-peak) as a fraction of output current.
    # The user provides `k_ripple`, so ΔI = k * Iout.
    delta_i = k_ripple * Iout

    # Inductance estimate. For a boost converter, during the switch-on interval
    # the inductor voltage is Vin and current slope di/dt = Vin / L. Over the
    # on-time (D / f) the change in current is ΔI, so L = Vin * D / (ΔI * f).
    # Units: Vin (V), D (unitless), ΔI (A), f (Hz) -> L in Henries (H).
    L = (Vin * D) / (delta_i * f_sw)

    # Allowed output voltage ripple in volts. User supplies fraction dv_frac
    # (e.g. 0.01 for 1% ripple), so ΔV = dv_frac * Vout.
    delta_v = dv_frac * Vout

    # Simple output capacitance estimate for a boost converter. Assuming the
    # capacitor supplies the output current during the switch-off interval,
    # an approximate relation is C = (Iout * D) / (f * ΔV).
    # This is a first-order approximation and ignores ESR, ESL, and dynamic
    # effects; use it for initial sizing only.
    C = (Iout * D) / (f_sw * delta_v)

    # Update GUI labels with formatted results. We show small units (µH, µF)
    # by scaling L and C: 1 H = 1e6 µH, 1 F = 1e6 µF. Display duty cycle also
    # as a percentage for user convenience.
    lbl_d_val.config(text=f"{D:.4f} ({D*100:.2f} %)")
    lbl_li_val.config(text=f"{delta_i:.4f} A")
    lbl_l_val.config(text=f"{L*1e6:.3f} µH")
    lbl_cv_val.config(text=f"{delta_v:.4f} V")
    lbl_c_val.config(text=f"{C*1e6:.3f} µF")


# --- Build the GUI ---
# Create the main application window. `Tk()` constructs the root window.
root = tk.Tk()
# Set the window title shown in the window decoration.
root.title("Boost Converter Calculator")

# Create a frame with some padding to hold the widgets.
frm = ttk.Frame(root, padding=12)
# Use the grid geometry manager; place the frame in the root window.
frm.grid(sticky="NSEW")
# Allow the single top-level grid cell to expand when the window is resized.
root.columnconfigure(0, weight=1)
root.rowconfigure(0, weight=1)

# --- Input fields ---
# For each input we create a Label (description) and Entry (editable field),
# then place them into the grid. We also insert reasonable default values so
# the user can click Calculate immediately.

ttk.Label(frm, text="Input Voltage Vin (V):").grid(row=0, column=0, sticky="W", pady=2)
ent_vin = ttk.Entry(frm)
ent_vin.grid(row=0, column=1, pady=2)
ent_vin.insert(0, "12")  # default: 12 V

ttk.Label(frm, text="Output Voltage Vout (V):").grid(row=1, column=0, sticky="W", pady=2)
ent_vout = ttk.Entry(frm)
ent_vout.grid(row=1, column=1, pady=2)
ent_vout.insert(0, "24")  # default: 24 V

ttk.Label(frm, text="Output Current Iout (A):").grid(row=2, column=0, sticky="W", pady=2)
ent_iout = ttk.Entry(frm)
ent_iout.grid(row=2, column=1, pady=2)
ent_iout.insert(0, "2")  # default: 2 A

ttk.Label(frm, text="Switching Frequency f (Hz):").grid(row=3, column=0, sticky="W", pady=2)
ent_f = ttk.Entry(frm)
ent_f.grid(row=3, column=1, pady=2)
ent_f.insert(0, "200000")  # default: 200 kHz

ttk.Label(frm, text="Inductor ripple fraction (k, e.g. 0.3):").grid(row=4, column=0, sticky="W", pady=2)
ent_k = ttk.Entry(frm)
ent_k.grid(row=4, column=1, pady=2)
ent_k.insert(0, "0.3")  # default: 30% ripple of Iout

ttk.Label(frm, text="Allowed voltage ripple fraction (e.g. 0.01):").grid(row=5, column=0, sticky="W", pady=2)
ent_dv = ttk.Entry(frm)
ent_dv.grid(row=5, column=1, pady=2)
ent_dv.insert(0, "0.01")  # default: 1% voltage ripple


# --- Calculate button ---
# When pressed it calls the `calculate` function defined above.
btn_calc = ttk.Button(frm, text="Calculate", command=calculate)
btn_calc.grid(row=6, column=0, columnspan=2, pady=(8,12), sticky="EW")


# --- Output labels ---
# A horizontal separator, then labels showing computed values. Initially they
# display '-' until a calculation is performed.
sep = ttk.Separator(frm, orient="horizontal")
sep.grid(row=7, column=0, columnspan=2, sticky="EW", pady=6)

ttk.Label(frm, text="Duty Cycle D:").grid(row=8, column=0, sticky="W")
lbl_d_val = ttk.Label(frm, text="-")
lbl_d_val.grid(row=8, column=1, sticky="E")

ttk.Label(frm, text="Inductor ripple ΔI:").grid(row=9, column=0, sticky="W")
lbl_li_val = ttk.Label(frm, text="-")
lbl_li_val.grid(row=9, column=1, sticky="E")

ttk.Label(frm, text="Inductance L:").grid(row=10, column=0, sticky="W")
lbl_l_val = ttk.Label(frm, text="-")
lbl_l_val.grid(row=10, column=1, sticky="E")

ttk.Label(frm, text="Allowed voltage ripple ΔV:").grid(row=11, column=0, sticky="W")
lbl_cv_val = ttk.Label(frm, text="-")
lbl_cv_val.grid(row=11, column=1, sticky="E")

ttk.Label(frm, text="Capacitance C:").grid(row=12, column=0, sticky="W")
lbl_c_val = ttk.Label(frm, text="-")
lbl_c_val.grid(row=12, column=1, sticky="E")


# Make the two columns expand proportionally when the window resizes. This
# ensures the Entry widgets grow horizontally and keep the layout pleasant.
for i in range(2):
    frm.columnconfigure(i, weight=1)


# Start the GUI main loop. This call blocks until the user closes the window.
root.mainloop()