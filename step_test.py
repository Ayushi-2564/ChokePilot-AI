"""
Open-Loop Step Test & Dynamic System Identification
Honeywell Hackathon - Autonomous Production Choke Controller

Generates step response dataset, fits empirical control-oriented dynamic models,
and saves diagnostic plots.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
from well_simulator import NaturallyFlowingWellSimulator

def run_open_loop_step_test():
    """Execute step test protocol across multiple choke positions."""
    sim = NaturallyFlowingWellSimulator(seed=42)
    sim.reset(initial_choke=0.0)
    
    # Schedule of choke step changes (Choke %, duration in hours)
    schedule = [
        (0.0, 10),   # 0-10 hr: Shut-in
        (10.0, 15),  # 10-25 hr: Step to 10%
        (25.0, 15),  # 25-40 hr: Step to 25%
        (40.0, 15),  # 40-55 hr: Step to 40%
        (60.0, 15),  # 55-70 hr: Step to 60%
        (80.0, 15),  # 70-85 hr: Step to 80%
        (100.0, 15)  # 85-100 hr: Step to 100%
    ]
    
    data = []
    current_time = 0
    
    for choke, duration in schedule:
        for _ in range(duration):
            q, whp, flp, bhp = sim.step(choke, dt=1.0, add_noise=True)
            data.append({
                'Time_hr': current_time,
                'Choke_Position_pct': choke,
                'Oil_Flow_Rate_bbl_hr': q,
                'Wellhead_Pressure_psi': whp,
                'Flowline_Pressure_psi': flp,
                'Bottom_Hole_Pressure_psi': bhp
            })
            current_time += 1
            
    df = pd.DataFrame(data)
    df.to_csv("Autonomous_Choke_Control_Simulated_Dataset.csv", index=False)
    print(f"Generated dataset: Autonomous_Choke_Control_Simulated_Dataset.csv ({len(df)} rows)")
    return df

def generate_static_operating_envelope():
    """Compute and plot static operating curves across 0 to 100% choke opening."""
    sim = NaturallyFlowingWellSimulator()
    curve_data = sim.get_steady_state_curve(u_range=np.linspace(0, 100, 201))
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 9), sharex=True)
    fig.suptitle("Static Operating Envelope & Process Sensitivity (Steady-State Curves)", fontsize=14, fontweight='bold')
    
    # 1. Flow Rate Q vs Choke
    axes[0, 0].plot(curve_data['u'], curve_data['Q'], 'b-', linewidth=2.5)
    axes[0, 0].set_ylabel("Oil Flow Rate Q (bbl/hr)", fontweight='bold')
    axes[0, 0].grid(True, linestyle='--', alpha=0.6)
    axes[0, 0].set_title("Choke vs Oil Flow Rate Q")
    
    # 2. Wellhead Pressure WHP vs Choke
    axes[0, 1].plot(curve_data['u'], curve_data['WHP'], 'r-', linewidth=2.5)
    axes[0, 1].axhline(y=350, color='darkred', linestyle='--', linewidth=1.5, label='Safe WHP Min Limit (350 psi)')
    axes[0, 1].set_ylabel("Wellhead Pressure WHP (psi)", fontweight='bold')
    axes[0, 1].grid(True, linestyle='--', alpha=0.6)
    axes[0, 1].legend(loc='upper right')
    axes[0, 1].set_title("Choke vs Wellhead Pressure WHP")
    
    # 3. Flowline Pressure FLP vs Choke
    axes[1, 0].plot(curve_data['u'], curve_data['FLP'], 'g-', linewidth=2.5)
    axes[1, 0].set_xlabel("Choke Position u (%)", fontweight='bold')
    axes[1, 0].set_ylabel("Flowline Pressure FLP (psi)", fontweight='bold')
    axes[1, 0].grid(True, linestyle='--', alpha=0.6)
    axes[1, 0].set_title("Choke vs Flowline Pressure FLP")
    
    # 4. Bottom Hole Pressure BHP vs Choke
    axes[1, 1].plot(curve_data['u'], curve_data['BHP'], 'purple', linewidth=2.5)
    axes[1, 1].axhline(y=2100, color='indigo', linestyle='--', linewidth=1.5, label='Safe BHP Min Limit (2100 psi)')
    axes[1, 1].set_xlabel("Choke Position u (%)", fontweight='bold')
    axes[1, 1].set_ylabel("Bottom Hole Pressure BHP (psi)", fontweight='bold')
    axes[1, 1].grid(True, linestyle='--', alpha=0.6)
    axes[1, 1].legend(loc='upper right')
    axes[1, 1].set_title("Choke vs Bottom Hole Pressure BHP")
    
    plt.tight_layout()
    plt.savefig("static_operating_curves.png", dpi=300)
    plt.close()
    print("Saved plot: static_operating_curves.png")

def plot_step_test_results(df):
    """Plot time-series response of open-loop step test."""
    fig, axes = plt.subplots(5, 1, figsize=(12, 11), sharex=True)
    fig.suptitle("Open-Loop Step Test Response (Process Characterization)", fontsize=14, fontweight='bold')
    
    # Choke Position
    axes[0].step(df['Time_hr'], df['Choke_Position_pct'], 'k-', where='post', linewidth=2.0)
    axes[0].set_ylabel("Choke u (%)", fontweight='bold')
    axes[0].grid(True, linestyle='--', alpha=0.6)
    axes[0].set_title("Choke Opening Step Commands")
    
    # Flow Rate Q
    axes[1].plot(df['Time_hr'], df['Oil_Flow_Rate_bbl_hr'], 'b-', linewidth=1.8)
    axes[1].set_ylabel("Q (bbl/hr)", fontweight='bold')
    axes[1].grid(True, linestyle='--', alpha=0.6)
    
    # WHP
    axes[2].plot(df['Time_hr'], df['Wellhead_Pressure_psi'], 'r-', linewidth=1.8)
    axes[2].axhline(y=350, color='darkred', linestyle='--', label='Min WHP Limit (350 psi)')
    axes[2].set_ylabel("WHP (psi)", fontweight='bold')
    axes[2].grid(True, linestyle='--', alpha=0.6)
    axes[2].legend(loc='upper right')
    
    # FLP
    axes[3].plot(df['Time_hr'], df['Flowline_Pressure_psi'], 'g-', linewidth=1.8)
    axes[3].set_ylabel("FLP (psi)", fontweight='bold')
    axes[3].grid(True, linestyle='--', alpha=0.6)
    
    # BHP
    axes[4].plot(df['Time_hr'], df['Bottom_Hole_Pressure_psi'], 'purple', linewidth=1.8)
    axes[4].axhline(y=2100, color='indigo', linestyle='--', label='Min BHP Limit (2100 psi)')
    axes[4].set_ylabel("BHP (psi)", fontweight='bold')
    axes[4].set_xlabel("Time (hours)", fontweight='bold')
    axes[4].grid(True, linestyle='--', alpha=0.6)
    axes[4].legend(loc='upper right')
    
    plt.tight_layout()
    plt.savefig("open_loop_step_test_results.png", dpi=300)
    plt.close()
    print("Saved plot: open_loop_step_test_results.png")

if __name__ == "__main__":
    df = run_open_loop_step_test()
    generate_static_operating_envelope()
    plot_step_test_results(df)
