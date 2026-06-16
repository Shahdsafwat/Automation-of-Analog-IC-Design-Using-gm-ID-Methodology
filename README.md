# ⚡ Automation of Analog IC Design Using gm/ID Methodology

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python"/>
  <img src="https://img.shields.io/badge/Cadence-Virtuoso-red?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Domain-Analog%20IC%20Design-purple?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge"/>
</p>

---

## 📌 Overview

This graduation project automates the analog circuit design process using the **gm/ID methodology**, replacing manual, error-prone hand calculations with a systematic Python-based automation tool. The tool generates key transistor design parameters, validates them through Cadence Virtuoso simulations, and ensures designs meet target performance specifications.

---

## 🎯 Objectives

| Objective | Description |
|-----------|-------------|
| 🔧 **Efficient Design** | Automate parameter extraction to reduce design time and complexity |
| 📊 **Systematic Flow** | Replace square-law approximations with simulation-based lookup charts |
| 💻 **GUI Tool** | Provide an interactive interface for designers |
| 🖥️ **Terminal Output** | Display computed parameters directly in the terminal |
| 🔁 **Flexible Support** | Support both N-MOS and P-MOS transistors across multiple channel lengths |
| 🚧 **Design Challenges** | Address short-channel effects where classical models fail |

---

## 📖 Background

### Why gm/ID Methodology?

The **transconductance efficiency (gm/ID)** is a key figure of merit in analog design:

- `gm = ΔIout / ΔVctr` — how well a transistor converts voltage to current
- `GBW = gm / (2πCL)` — higher gm → wider bandwidth
- `GM ∝ 1/NOISE` — higher gm → lower noise
- `TE = What you want / What you pay` — efficiency metric linking gm (gain) to ID (power)

### Why MOSFET over BJT?

| Parameter | BJT | MOSFET |
|-----------|-----|--------|
| `gm/Ic` | `1/Vt` → **constant** | `2/Vov` → **variable** |
| Flexibility | Low | High ✅ |

→ MOSFET's **variable gm/ID** makes it the better choice for low-power, high-efficiency analog design.

### Why Not the Square Law?

The classical square-law model `ID = ½ μn Cox (W/L) Vov²` works for long-channel devices (L = 240nm) but **fails for short channels** (L = 60nm) due to short-channel effects.

The gm/ID methodology uses **BSIM4 simulation data** instead, capturing real device behavior across all inversion regions:

- **Weak Inversion** → high gm/ID, limited speed
- **Moderate Inversion** → optimal trade-off ✅
- **Strong Inversion** → high speed, low gm/ID

---

## 📐 Design Problem & Solution

### Design Problem
Manual sizing of MOSFET transistors in analog circuits (e.g., Common-Source Amplifier) requires iterative hand calculations that are time-consuming and inaccurate for modern process nodes.

### Solution: gm/ID-Based Automation

**Step 1 — Compute gm:**
```
Av = gm × Rout
GBW = gm / (2π × CL)  →  gm = GBW × 2π × CL
```

**Step 2 — Compute ID:**
```
Power = ID × VDD  →  ID = Power / VDD
```

**Step 3 — Compute gds (output conductance):**
```
Rout = r_dsn // r_dsp
Av = gm / (gdsn + gdsp)
r_dsp = 2 × r_dsn  →  gdsp = 0.5 × gdsn
```

---

## 📊 Generation Charts

Pre-generated lookup charts for both **N-MOS** and **P-MOS** across 5 channel lengths (60nm → 300nm):

### N-MOS Charts
1. **Intrinsic Gain** `gm/gds` vs `gm/ID`
2. **Drain Current** `ID` vs `gm/ID`
3. **gm/ID** vs `VGS`

### P-MOS Charts
1. **Intrinsic Gain** `gm/gds` vs `gm/ID`
2. **Drain Current** `ID` vs `gm/ID`
3. **gm/ID** vs `VSG`

---

## 🧪 Design Example: Common-Source Amplifier

### Specifications
| Parameter | Target |
|-----------|--------|
| Gain (Av) | ≥ 2 V/V |
| Bandwidth (BW) | ≥ 10 GHz |
| Power | ≤ 1.5 mW |
| CL | 50 fF |
| VDD | 1 V |

### N-MOS Sizing Result

| Parameter | Hand Calculation | Python Automation |
|-----------|-----------------|-------------------|
| gm | 6.28 mS | 6.28 mS |
| ID | 1.5 mA | 1.5 mA |
| gm/ID | 4.18 (take = 8) | 8.38 |
| gm/gdsn | 3 | 3 |
| Ln | 60 nm | 60 nm |
| Wref | 10 μm | 10 μm |
| Id-ref | 1.4 mA | 1.2 mA |
| Wn | 10.7 μm | 12.5 μm |
| VGS | 475 mV | 480 mV |

### P-MOS Sizing Result

| Parameter | Hand Calculation | Python Automation |
|-----------|-----------------|-------------------|
| gm | 6 mS | 6.28 mS |
| ID | 1.5 mA | 1.5 mA |
| gm/ID | 4 (min) | 4.19 |
| gm/gdsp | 6 | 6 |
| Lp | 180 nm | 180 nm |
| Wref | 10 μm | 10 μm |
| Id-ref | 0.67 mA | 0.63 mA |
| Wp | 22.38 μm | 23.8 μm |
| VSG | 750 mV | 730 mV |

---

## ✅ Simulation Results (Cadence Virtuoso)

| Parameter | Target | Achieved | % Achieved |
|-----------|--------|----------|------------|
| AV | ≥ 6.02 dB | 7.748 dB | ✅ 100% |
| BW | ≥ 10 GHz | 8.604 GHz | ⚠️ 86.04% |
| Power | < 1.5 mW | 1.325 mW | ✅ 100% |

---

## 🔮 Conclusion & Future Works

### Conclusion
The project successfully streamlined analog circuit design using the gm/ID methodology — enhancing efficiency, reducing complexity, and enabling optimal solutions with high performance and low power consumption.

### Future Works
Further research could explore **dynamic VDS analysis** to expand the methodology's practical applications and optimize circuit performance.

---

## 👩‍💻 Team

| Name | Role |
|------|------|
| **Shahd Safwat** | Team Member |
| **Asmaa Ahmed** | Team Member |
| **Hagar Ali** | Team Member |

### Supervisors
- **Dr. Diaa El-Din Mahmoud**
- **Dr. Amina Abdel Samee**

---

## 🔗 Connect

<p>
  <a href="https://www.linkedin.com/in/shahd-safwat-mohamed-965213262">
    <img src="https://img.shields.io/badge/LinkedIn-Shahd%20Safwat-blue?style=flat&logo=linkedin"/>
  </a>
  &nbsp;
  <a href="https://github.com/Shahdsafwat">
    <img src="https://img.shields.io/badge/GitHub-Shahdsafwat-black?style=flat&logo=github"/>
  </a>
</p>

---

<p align="center"><i>وَآخِرُ دَعْوَاهُمْ أَنِ الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ 🤍</i></p>
