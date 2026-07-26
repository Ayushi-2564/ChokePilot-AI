# ChokePilot AI 🛢️⚡
### Autonomous Production Choke Controller for Single Naturally Flowing Oil Wells

[![Author](https://img.shields.io/badge/Author-Ayushi%20Chauhan-blue.svg)](https://github.com/)
[![Python](https://img.shields.io/badge/Python-3.11-green.svg)](https://python.org)
[![Control](https://img.shields.io/badge/Algorithm-Model%20Predictive%20Control%20(MPC)-orange.svg)]()
[![Interface](https://img.shields.io/badge/SCADA-Interactive%20Web%20Station-purple.svg)]()

---

## 📌 Executive Summary

**ChokePilot AI** is an advanced process automation and dynamic envelope protection system engineered for single naturally flowing oil wells. In petroleum production, the wellhead choke valve is the primary manipulated variable governing oil flow rate ($Q$), wellhead pressure ($WHP$), and bottom-hole drawdown ($BHP$). Manual choke regulation often results in conservative oil production or risks exceeding safe well operating envelopes.

ChokePilot AI implements a receding-horizon **Model Predictive Controller (MPC)** operating at a fixed 1-hour control interval ($T_s = 1.0\text{ hr}$). Based on a 5-hour prediction horizon ($N_p = 5$) and 3-hour control horizon ($N_c = 3$), ChokePilot AI calculates optimal choke opening trajectories $u\ (\%)$ while enforcing hard choke ramp rate constraints ($|\Delta u| \le 5.0\%/\text{hr}$) and protecting active pressure boundaries:
- **Wellhead Pressure**: $WHP \ge 350.0\text{ psi}$
- **Bottom Hole Pressure**: $BHP \ge 2100.0\text{ psi}$
- **Flowline Pressure**: $150.0 \le FLP \le 600.0\text{ psi}$

---

## 📐 Petroleum Engineering First-Principles Mathematics

The digital twin simulator (`well_simulator.py`) couples physical reservoir inflow, tubing lift hydrostatic/friction losses, non-linear choke orifice equations, and flowline header hydraulics:

1. **Reservoir Inflow Performance Relationship (IPR)** (Vogel / Darcy):
   $$BHP = P_{\text{res}} - 3.5 \cdot Q - 0.005 \cdot Q^2 \quad (P_{\text{res}} = 3200\text{ psi})$$

2. **Tubing Performance Relationship (TPR)** (Hydrostatic + Friction):
   $$WHP = BHP - \Delta P_{\text{hydro}} - 0.008 \cdot Q^{1.85} \quad (\Delta P_{\text{hydro}} = 1200\text{ psi})$$

3. **Production Choke Orifice Flow**:
   $$Q = 6.2 \cdot \left(\frac{u}{100}\right)^{0.85} \sqrt{WHP - FLP}$$

4. **Flowline Downstream Hydraulics**:
   $$FLP = P_{\text{sep}} + 0.012 \cdot Q^{1.75} \quad (P_{\text{sep}} = 150\text{ psi})$$

---

## 🎯 Benchmark Operating Scenarios

- **Scenario A: Startup from Shut-In ($0 \to 120\text{ bbl/hr}$)**
  - Brings well safely from shut-in ($u=0\%$) to $120\text{ bbl/hr}$ target. Ramps choke at the maximum safe rate ($+5.0\%/\text{hr}$) over 11 hours to reach steady-state opening $u=58.5\%$. Zero envelope breaches.
- **Scenario B: Dynamic Target Tracking ($100 \to 150 \to 115\text{ bbl/hr}$)**
  - Multi-step target tracking. MPC tracks setpoint shifts smoothly while keeping WHP and BHP well within safe operational margins.
- **Scenario C: Infeasible Target Management (Requested $220\text{ bbl/hr}$)**
  - Requested target exceeds well safe capacity. Opening choke $>79.5\%$ would pull $WHP < 350\text{ psi}$. ChokePilot AI automatically caps choke at **~79.5% opening**, settling safely at max safe flow (**~158 bbl/hr**).

---

## 💻 Web SCADA Control Station Features

The web control dashboard (`index.html`) provides a dark/light mode SCADA interface:
- **☀️/🌙 Theme Switcher**: Toggle between Industrial Dark Mode and Light Mode.
- **🏭 Interactive PFD Process Flow Diagram**: Visual flow schematic with dynamic pressure callouts.
- **⚡ Real-Time Live Telemetry Streaming**: 1.5s interval step updates with animated line/radial/bar charts.
- **🤖 AI Copilot Drawer**: Floating AI assistant drawer for choke movement logic and envelope analysis.
- **📜 Live SCADA Terminal Log**: Dynamic real-time console appending telemetry steps and safety actions.
- **🔒 Session Authentication**: SCADA Login / Logout screen.

---

## 🚀 Quick Start Guide

### 1. Run the Python Simulation Scenarios
```bash
# Execute step test characterization and scenarios A, B, C
python run_scenarios.py
```

### 2. Launch the SCADA Web Control Station
Option A: Double click `index.html` to open directly in any web browser.  
Option B: Run a local HTTP server:
```bash
python -m http.server 8000
# Open http://localhost:8000 in your browser
```

### 3. Generate PDF Technical Reports
```bash
# Generate the Technical & Evaluation Report PDF
python generate_technical_report_v2.py

# Generate the Full Source Code PDF
python generate_source_code_pdf.py
```

---

## 📁 Repository Structure

```
.
├── index.html                               # Interactive SCADA Web Station (HTML5 / Vanilla CSS / JS)
├── well_simulator.py                        # Dynamic Petroleum First-Principles Well Simulator
├── mpc_controller.py                        # Model Predictive Controller (MPC) Core
├── step_test.py                             # Open-Loop Step Testing & FOPDT System ID
├── run_scenarios.py                         # Execution Harness for Scenarios A, B, C & Trend Plots
├── generate_technical_report_v2.py          # ReportLab PDF Generator for Technical Report
├── generate_source_code_pdf.py              # ReportLab PDF Generator for Codebase PDF
├── create_submission.py                     # Zip Packaging Script
├── Autonomous_Production_Choke_Controller.ipynb  # Step-by-step Jupyter Notebook
├── ChokePilot_AI_Technical_Report.pdf       # Formatted PDF Technical Submission Report
├── ChokePilot_AI_Source_Code.pdf            # Complete Source Code Repository PDF
├── README.md                                # GitHub Repository Documentation
└── submission_package.zip                   # Complete Submission Zip Archive
```

---

## 👤 Author & Contact

- **Author**: **Ayushi Chauhan**  
- **Role**: Lead Petroleum / Control Systems Engineer  
- **Submission**: Honeywell Problem Statement 3 - Autonomous Production Choke Controller  

---
*Developed for Autonomous Production Choke Control for Single Naturally Flowing Oil Wells.*
