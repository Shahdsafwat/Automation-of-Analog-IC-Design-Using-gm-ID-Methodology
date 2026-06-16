import tkinter as tk
from tkinter import messagebox, filedialog
import math
import pandas as pd
import numpy as np
from scipy.interpolate import interp1d

# Global variables for file paths
nmos_gain_file = 'Intrnsicgain_nmos.csv'  # Default value
nmos_id_file = 'ID_nmos_W_10u.csv'  # Default value
nmos_te_file = 'TE.csv'  # Default value

pmos_gain_file = 'PMOS_intrensic_gain_gmOverID.csv'  # Default value
pmos_id_file = 'PMOS_ID_GMoverID_W_10.csv'  # Default value
pmos_te_file = 'PMOS_TE.csv'  # Default value


# File upload functions
def upload_nmos_gain():
    global nmos_gain_file
    file_path = filedialog.askopenfilename(title="Select NMOS Intrinsic Gain File", filetypes=[("CSV Files", "*.csv")])
    if file_path:
        try:
            nmos_gain_file = file_path
            nmos_gain_label.config(text=f"Selected: {file_path.split('/')[-1]}", foreground="green")
            update_status("NMOS intrinsic gain data uploaded successfully.", "green")
        except Exception as e:
            update_status(f"Error: {e}", "red")


def upload_nmos_id():
    global nmos_id_file
    file_path = filedialog.askopenfilename(title="Select NMOS ID Data File", filetypes=[("CSV Files", "*.csv")])
    if file_path:
        try:
            nmos_id_file = file_path
            nmos_id_label.config(text=f"Selected: {file_path.split('/')[-1]}", foreground="green")
            update_status("NMOS ID data uploaded successfully.", "green")
        except Exception as e:
            update_status(f"Error: {e}", "red")


def upload_nmos_te():
    global nmos_te_file
    file_path = filedialog.askopenfilename(title="Select NMOS TE Data File", filetypes=[("CSV Files", "*.csv")])
    if file_path:
        try:
            nmos_te_file = file_path
            nmos_te_label.config(text=f"Selected: {file_path.split('/')[-1]}", foreground="green")
            update_status("NMOS TE data uploaded successfully.", "green")
        except Exception as e:
            update_status(f"Error: {e}", "red")


def upload_pmos_gain():
    global pmos_gain_file
    file_path = filedialog.askopenfilename(title="Select PMOS Intrinsic Gain File", filetypes=[("CSV Files", "*.csv")])
    if file_path:
        try:
            pmos_gain_file = file_path
            pmos_gain_label.config(text=f"Selected: {file_path.split('/')[-1]}", foreground="green")
            update_status("PMOS intrinsic gain data uploaded successfully.", "green")
        except Exception as e:
            update_status(f"Error: {e}", "red")


def upload_pmos_id():
    global pmos_id_file
    file_path = filedialog.askopenfilename(title="Select PMOS ID Data File", filetypes=[("CSV Files", "*.csv")])
    if file_path:
        try:
            pmos_id_file = file_path
            pmos_id_label.config(text=f"Selected: {file_path.split('/')[-1]}", foreground="green")
            update_status("PMOS ID data uploaded successfully.", "green")
        except Exception as e:
            update_status(f"Error: {e}", "red")


def upload_pmos_te():
    global pmos_te_file
    file_path = filedialog.askopenfilename(title="Select PMOS TE Data File", filetypes=[("CSV Files", "*.csv")])
    if file_path:
        try:
            pmos_te_file = file_path
            pmos_te_label.config(text=f"Selected: {file_path.split('/')[-1]}", foreground="green")
            update_status("PMOS TE data uploaded successfully.", "green")
        except Exception as e:
            update_status(f"Error: {e}", "red")


def update_status(message, color="black"):
    status_label.config(text=message, foreground=color)
    pro.after(5000, lambda: status_label.config(text=""))  # Clear message after 5 seconds


def notify_user(message):
    messagebox.showinfo("Notification", message)


def calculate():
    try:
        # Extract input values
        gain = float(entry_gain.get())
        bandwidth = float(entry_bandwidth.get())
        power = float(entry_power.get())
        Cl = float(entry_cl.get())
        VDD = float(entry_vdd.get())

        Wref = 10e-6  # Reference width for both NMOS and PMOS
        gm = 2 * math.pi * Cl * bandwidth * gain
        Iref = power / VDD
        gdsn = gm / (1.5 * gain)

        # NMOS Calculations
        gm_id_nmos = 2 * (gm / Iref)
        gdsp_pmos = 0.5 * gdsn
        Rout_nmos = gdsn / gdsp_pmos
        gds_nmos = 1 / Rout_nmos
        gm_gds_nmos = 1.5 * gain

        nmos_results = f"===== NMOS Calculations =====\n"
        nmos_results += f"gm: {gm:.2e} S\n"
        nmos_results += f"Iref: {Iref:.2e} A\n"
        nmos_results += f"gm/id: {gm_id_nmos:.2f} 1/V\n"
        nmos_results += f"Rout: {Rout_nmos:.2f} ohm\n"
        nmos_results += f"gm/gds: {gm_gds_nmos:.2f}\n\n"

        # NMOS L Extraction
        data = pd.read_csv(nmos_gain_file)
        bsim4 = data.iloc[:, 0]
        columns = data.columns[1:]

        L_extracted_nmos = None
        for col in columns:
            cleaned_col_name = col.strip()
            col_values = data[cleaned_col_name].values
            interp_func = interp1d(col_values, bsim4, fill_value="extrapolate")
            try:
                L_value = interp_func(gm_id_nmos)
                if L_value is not None and not math.isnan(L_value) and L_value != float('-inf'):
                    L_extracted_nmos = cleaned_col_name.split('"Ln" ')[1].split(')')[0]
                    nmos_results += f"Ln: {L_extracted_nmos} m\n"  # Add to results text
                    print(f"L_n: {L_extracted_nmos} m")
                    break
            except Exception as e:
                nmos_results += f"NMOS L interpolation error: {e}\n"

        # NMOS IDn Calculation
        IDn_nmos = None
        if L_extracted_nmos is not None:
            data_id = pd.read_csv(nmos_id_file)
            bsim4_id = data_id.iloc[:, 0]
            col_name = f'value(OP(/M0" "id") "Ln" {L_extracted_nmos}) vs value(OP("/M0" "gmoverid") "Ln" {L_extracted_nmos}) (A)"'
    
            if col_name.strip() in data_id.columns:
                interp_func_id = interp1d(bsim4_id, data_id[col_name.strip()].values, fill_value="extrapolate")
                try:
                    IDn_nmos = interp_func_id(gm_id_nmos)
                    nmos_results += f"IDn: {IDn_nmos:.2e} A\n"  # Add to results text
                    print(f"IDn: {IDn_nmos:.2e} A")
                except Exception as e:
                    nmos_results += f"NMOS IDn interpolation error: {e}\n"

        # NMOS Wn Calculation
        Wn_nmos = (Iref * Wref) / IDn_nmos if IDn_nmos else None
        if Wn_nmos:
            nmos_results += f"Wn: {Wn_nmos:.2e} m\n"  # Add to results text
            print(f"Wn (NMOS): {Wn_nmos:.2e} m")

        # NMOS VGS Calculation
        data_te = pd.read_csv(nmos_te_file)
        vgs_values = data_te.iloc[:, 0].values
        VGS_nmos = None

        for col in data_te.columns[1:]:
            interp_func_vgs = interp1d(data_te[col].values, vgs_values, fill_value="extrapolate")
            try:
                VGS_value = interp_func_vgs(gm_id_nmos)
                if VGS_value is not None and not math.isnan(VGS_value) and VGS_value != float('-inf'):
                    VGS_nmos = VGS_value
                    nmos_results += f"VGS: {VGS_nmos:.2f} V\n"
                    break
            except Exception as e:
                nmos_results += f"NMOS VGS interpolation error: {e}\n"
        
        # PMOS Calculations
        gm_id_pmos = gm / Iref
        gdsp_pmos = 0.5 * gdsn
        Rout_pmos = 1 / gdsp_pmos
        gds_pmos = 1 / Rout_pmos
        gm_gds_pmos = gm / gds_pmos

        pmos_results = f"===== PMOS Calculations =====\n"
        pmos_results += f"gm: {gm:.2e} S\n"
        pmos_results += f"Iref: {Iref:.2e} A\n"
        pmos_results += f"gm/id: {gm_id_pmos:.2f} 1/V\n"
        pmos_results += f"Rout: {Rout_pmos:.2f} ohm\n"
        pmos_results += f"gm/gds: {gm_gds_pmos:.2f}\n\n"

        # PMOS L Extraction
        data = pd.read_csv(pmos_gain_file)
        bsim4 = data.iloc[:, 0]
        L_extracted_pmos = None
        L_formatted_pmos = None

        for col in data.columns[1:]:
            if '"Lp"' in col:
                interp_func = interp1d(data[col].values, bsim4, bounds_error=False, fill_value=np.nan)
                try:
                    L_value = interp_func(gm_id_pmos)
                    if not np.isnan(L_value):
                        L_original = col.split('"Lp" ')[1].split(')')[0]
                        L_extracted_pmos = float(L_original) * 3
                        L_formatted_pmos = f"{L_extracted_pmos:.1e}"
                        # Don't add Lp to results here - will add at the end
                        break
                except Exception as e:
                    pmos_results += f"PMOS L interpolation error: {e}\n"
                    print(f"PMOS L interpolation error: {e}")

        # PMOS IDp Calculation
        IDp_pmos = None
        if L_formatted_pmos:
            data_id = pd.read_csv(pmos_id_file)
            for col in data_id.columns[1:]:
                if f'"Lp" {L_formatted_pmos}' in col:
                    interp_func_id = interp1d(data_id.iloc[:, 0], 
                                        data_id[col].values, 
                                        bounds_error=False, 
                                        fill_value=np.nan)
                    try:
                        IDp_pmos = interp_func_id(gm_id_pmos)
                        if not np.isnan(IDp_pmos):
                            # Don't add IDp to results here - will add at the end
                            print(f"IDp: {IDp_pmos:.2e} A")
                            break
                    except Exception as e:
                        pmos_results += f"PMOS IDp interpolation error: {e}\n"

        # PMOS Wp Calculation
        Wp_pmos = (Iref * Wref) / IDp_pmos if IDp_pmos else None
        # Don't add Wp to results here - will add at the end
        if Wp_pmos:
            print(f"Wp (PMOS): {Wp_pmos:.2e} m")

        # PMOS VSG Calculation
        data_te = pd.read_csv(pmos_te_file)
        vgs_values_p = data_te.iloc[:, 0].values
        VSG_pmos = None

        for col in data_te.columns[1:]:
            if L_formatted_pmos and f'"Lp" {L_formatted_pmos}' in col:
                interp_func_vgs = interp1d(data_te[col].values, vgs_values_p, bounds_error=False, fill_value=np.nan)
                try:
                    VSG_value = interp_func_vgs(gm_id_pmos)
                    if not np.isnan(VSG_value):
                        VSG_pmos = VSG_value
                        # Don't add VSG to results here - will add at the end
                        print(f"VSG: {VSG_pmos:.2f} V")
                        break
                except Exception as e:
                    pmos_results += f"PMOS VSG interpolation error: {e}\n"
        
        # Add all PMOS calculated parameters to results in correct order
        if L_formatted_pmos:
            pmos_results += f"Lp: {L_formatted_pmos} m\n"
            
        if IDp_pmos:
            pmos_results += f"IDp: {IDp_pmos:.2e} A\n"
            
        if Wp_pmos:
            pmos_results += f"Wp: {Wp_pmos:.2e} m\n"
            
        if VSG_pmos:
            pmos_results += f"VSG: {VSG_pmos:.2f} V\n"
        
        # Display results in text boxes
        output_nmos_text.delete(1.0, tk.END)
        output_nmos_text.insert(tk.END, nmos_results)
        
        output_pmos_text.delete(1.0, tk.END)
        output_pmos_text.insert(tk.END, pmos_results)
        
        # Notify user
        notify_user("Calculation Completed Successfully!")

    except ValueError as e:
        messagebox.showerror("Error", "Please enter valid numeric values for all fields.")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")


# Create the main window
pro = tk.Tk()
pro.geometry('1200x900+100+50')  # Adjusted window width since chart is removed
pro.resizable(True, True)
pro.title('GM/ID tool')
pro.config(background='#BDC3C7')

# Attempt to load the icon with error handling
try:
    pro.iconbitmap('C:\\Users\\mkw\\Desktop\\icon to ic design.ico')
except:
    pass

# Create frames
fr1 = tk.Frame(pro, width=700, height=200, bg='#2C3E50', padx=20, pady=20)
fr1.place(x=100, y=0)

# Create an improved frame for the upload buttons - with better structure and feedback
upload_frame = tk.Frame(pro, width=950, height=800, bg='#34495E', padx=15, pady=15, relief=tk.RAISED, bd=2)
upload_frame.place(x=1000, y=125)

fr2 = tk.Frame(pro, width=700, height=400, bg='#2C3E50', padx=20, pady=20)
fr2.place(x=100, y=550)

# Configure grid for better alignment
fr1.grid_columnconfigure(0, weight=1)
fr1.grid_columnconfigure(1, weight=1)

# Main heading
lbl1 = tk.Label(fr1, text="Hello!", fg='white', bg='#2C3E50', font=("Arial", 24, "bold"))
lbl1.grid(row=0, column=0, columnspan=2, pady=(0, 10))

# Description text
lbl2 = tk.Label(fr1, text="We're here to assist you in designing your circuit using the Gm/Id methodology", 
                fg='white', bg='#2C3E50', font=("Arial", 14))
lbl2.grid(row=1, column=0, columnspan=2, pady=(0, 30))

# Define consistent styles for labels and entries
label_style = {"fg": '#BDC3C7', "bg": '#2C3E50', "font": ("Arial", 15, "bold")}
entry_style = {"width": 20, "fg": '#2C3E50', "bg": '#BDC3C7', "justify": 'center'}
btn_style = {"width": 20, "fg": 'white', "bg": '#2C3E50', "font": ("Arial", 12), "cursor": "hand2", "relief": tk.RAISED}
file_label_style = {"fg": '#BDC3C7', "bg": '#34495E', "font": ("Arial", 9), "width": 35, "anchor": "w"}

# Create labels and fields in an organized way
labels_entries = [
    ("Gain (Av) (v/v)", "entry_gain"),
    ("Bandwidth (BW) in Hz", "entry_bandwidth"),
    ("Power (P) in Watts", "entry_power"),
    ("Capacitance (Cl) in Farads", "entry_cl"),
    ("Supply voltage (VDD) in Volts", "entry_vdd")
]

# Place elements in the grid with even spacing
for i, (label_text, entry_var) in enumerate(labels_entries):
    label = tk.Label(fr1, text=label_text, **label_style)
    label.grid(row=i+2, column=0, sticky='w', pady=15)
    
    entry = tk.Entry(fr1, **entry_style)
    entry.grid(row=i+2, column=1, sticky='e', pady=15, padx=(20, 0))
    
    # Store entry references in global variables
    globals()[entry_var] = entry

# Improved upload section title with better styling
upload_title = tk.Label(upload_frame, text="Data File Upload", fg='white', bg='#34495E', 
                        font=("Arial", 18, "bold"), padx=10, pady=5)
upload_title.grid(row=0, column=0, columnspan=2, pady=(0, 15), sticky='w')

# Create divider lines for NMOS and PMOS sections
nmos_section_label = tk.Label(upload_frame, text="NMOS Files", fg='white', bg='#34495E',
                             font=("Arial", 14, "bold"), padx=10)
nmos_section_label.grid(row=1, column=0, columnspan=2, pady=(5, 5), sticky='w')

divider1 = tk.Frame(upload_frame, height=2, bg='#ECF0F1')
divider1.grid(row=2, column=0, columnspan=2, sticky='ew', pady=(0, 10))

# Add file upload buttons with better layout and file selection feedback
# NMOS Buttons
upload_nmos_gain_btn = tk.Button(upload_frame, text="Upload NMOS Intrinsic Gain", 
                          command=upload_nmos_gain, **btn_style)
upload_nmos_gain_btn.grid(row=3, column=0, pady=5, padx=5, sticky='w')
nmos_gain_label = tk.Label(upload_frame, text="Default: Intrnsicgain_nmos.csv", **file_label_style)
nmos_gain_label.grid(row=3, column=1, pady=5, padx=5, sticky='w')

upload_nmos_id_btn = tk.Button(upload_frame, text="Upload NMOS ID Data", 
                       command=upload_nmos_id, **btn_style)
upload_nmos_id_btn.grid(row=4, column=0, pady=5, padx=5, sticky='w')
nmos_id_label = tk.Label(upload_frame, text="Default: ID_nmos_W_10u.csv", **file_label_style)
nmos_id_label.grid(row=4, column=1, pady=5, padx=5, sticky='w')

upload_nmos_te_btn = tk.Button(upload_frame, text="Upload NMOS TE Data", 
                       command=upload_nmos_te, **btn_style)
upload_nmos_te_btn.grid(row=5, column=0, pady=5, padx=5, sticky='w')
nmos_te_label = tk.Label(upload_frame, text="Default: TE.csv", **file_label_style)
nmos_te_label.grid(row=5, column=1, pady=5, padx=5, sticky='w')

# PMOS Section
pmos_section_label = tk.Label(upload_frame, text="PMOS Files", fg='white', bg='#34495E',
                             font=("Arial", 14, "bold"), padx=10)
pmos_section_label.grid(row=6, column=0, columnspan=2, pady=(20, 5), sticky='w')

divider2 = tk.Frame(upload_frame, height=2, bg='#ECF0F1')
divider2.grid(row=7, column=0, columnspan=2, sticky='ew', pady=(0, 10))

# PMOS Buttons
upload_pmos_gain_btn  =tk.Button(upload_frame, text="Upload PMOS Intrinsic Gain", 
                            command=upload_pmos_gain, **btn_style)
upload_pmos_gain_btn.grid(row=8, column=0, pady=5, padx=5, sticky='w')
pmos_gain_label = tk.Label(upload_frame, text="Default: PMOS_intrensic_gain_gmOverID.csv", **file_label_style)
pmos_gain_label.grid(row=8, column=1, pady=5, padx=5, sticky='w')

upload_pmos_id_btn = tk.Button(upload_frame, text="Upload PMOS ID Data", 
                       command=upload_pmos_id, **btn_style)
upload_pmos_id_btn.grid(row=9, column=0, pady=5, padx=5, sticky='w')
pmos_id_label = tk.Label(upload_frame, text="Default: PMOS_ID_GMoverID_W_10.csv", **file_label_style)
pmos_id_label.grid(row=9, column=1, pady=5, padx=5, sticky='w')

upload_pmos_te_btn = tk.Button(upload_frame, text="Upload PMOS TE Data", 
                       command=upload_pmos_te, **btn_style)
upload_pmos_te_btn.grid(row=10, column=0, pady=5, padx=5, sticky='w')
pmos_te_label = tk.Label(upload_frame, text="Default: PMOS_TE.csv", **file_label_style)
pmos_te_label.grid(row=10, column=1, pady=5, padx=5, sticky='w')

# Add status label with better position and styling
status_label = tk.Label(upload_frame, text="", fg='white', bg='#34495E', font=("Arial", 11, "italic"))
status_label.grid(row=11, column=0, columnspan=2, pady=20, padx=5, sticky='w')

# Calculate button with improved styling
button_frame = tk.Frame(pro, bg='#BDC3C7')
button_frame.place(x=400, y=450)

Btn_Calc = tk.Button(button_frame, text='Calculate', command=calculate, 
                    fg='white', bg='#2C3E50', font=("Arial", 16, "bold"), 
                    width=15, height=1, cursor="hand2", relief=tk.RAISED)
Btn_Calc.pack(pady=10)

# Text boxes for displaying results
fr2.grid_columnconfigure(0, weight=1)
fr2.grid_columnconfigure(1, weight=1)

output_nmos_text = tk.Text(fr2, width=40, height=15, fg='#2C3E50', bg='#ECF0F1', 
                          font=("Courier", 10), padx=5, pady=5)
output_nmos_text.grid(row=1, column=0, sticky='nsew', padx=10)

output_pmos_text = tk.Text(fr2, width=40, height=15, fg='#2C3E50', bg='#ECF0F1', 
                          font=("Courier", 10), padx=5, pady=5)
output_pmos_text.grid(row=1, column=1, sticky='nsew', padx=10)

output_Nmos = tk.Label(fr2, text="**  NMOS Calculations  **", fg='#ECF0F1', bg='#2C3E50', 
                      font=("Arial", 12, "bold"), justify='right')
output_Nmos.grid(row=0, column=0, pady=10)

output_pmos = tk.Label(fr2, text="**  PMOS Calculations  **", fg='#ECF0F1', bg='#2C3E50', 
                      font=("Arial", 12, "bold"), justify='left')
output_pmos.grid(row=0, column=1, pady=10)

# Start the main loop
pro.mainloop()