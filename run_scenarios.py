"""
Demonstration Scenarios Execution & Visualization
Honeywell Hackathon - Autonomous Production Choke Controller

Simulates and plots performance across three key scenarios:
1. Scenario A: Startup to Target
2. Scenario B: Dynamic Target Tracking
3. Scenario C: Infeasible Target & Safe Constraint Enforcement
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from well_simulator import NaturallyFlowingWellSimulator
from mpc_controller import AutonomousChokeMPC

def simulate_scenario(scenario_name, target_schedule, initial_choke=0.0, total_hours=40):
    """
    Run MPC controller simulation for a given scenario target schedule.
    
    Args:
        scenario_name (str): Identifier for scenario
        target_schedule (dict or function): Maps hour -> target_q
        initial_choke (float): Initial choke position %
        total_hours (int): Duration of simulation
    """
    sim = NaturallyFlowingWellSimulator(seed=123)
    mpc = AutonomousChokeMPC(sim)
    
    q, whp, flp, bhp = sim.reset(initial_choke=initial_choke)
    current_choke = initial_choke
    
    records = []
    
    for t in range(total_hours):
        # Determine target Q for current hour
        if callable(target_schedule):
            target_q = target_schedule(t)
        elif isinstance(target_schedule, dict):
            target_q = target_schedule.get(t, 100.0)
        else:
            target_q = float(target_schedule)
            
        current_state = (q, whp, flp, bhp)
        
        # Calculate optimal next choke position from MPC
        next_choke, du = mpc.compute_optimal_choke_move(current_state, current_choke, target_q)
        
        # Step simulator
        q_next, whp_next, flp_next, bhp_next = sim.step(next_choke, dt=1.0, add_noise=False)
        
        records.append({
            'Hour': t,
            'Target_Q': target_q,
            'Actual_Q': q_next,
            'WHP': whp_next,
            'FLP': flp_next,
            'BHP': bhp_next,
            'Choke_Position': next_choke,
            'Choke_Ramp': du
        })
        
        # Update states
        q, whp, flp, bhp = q_next, whp_next, flp_next, bhp_next
        current_choke = next_choke
        
    df = pd.DataFrame(records)
    return df

def plot_scenario_results(df, scenario_title, filename):
    """
    Generate professional multi-panel trends plot matching Honeywell specifications.
    """
    fig, axes = plt.subplots(5, 1, figsize=(12, 12), sharex=True)
    fig.suptitle(f"Autonomous Choke Controller Performance - {scenario_title}", fontsize=15, fontweight='bold', y=0.98)
    
    # Panel 1: Target vs Actual Oil Flow Rate Q
    axes[0].plot(df['Hour'], df['Target_Q'], 'r--', linewidth=2.0, label='Target Oil Rate (bbl/hr)')
    axes[0].plot(df['Hour'], df['Actual_Q'], 'b-', linewidth=2.5, label='Actual Oil Rate Q (bbl/hr)')
    axes[0].set_ylabel("Flow Rate Q\n(bbl/hr)", fontweight='bold')
    axes[0].grid(True, linestyle='--', alpha=0.6)
    axes[0].legend(loc='lower right', framealpha=0.9)
    axes[0].set_title("Oil Production Target Tracking")
    
    # Panel 2: Wellhead Pressure WHP
    axes[1].plot(df['Hour'], df['WHP'], 'g-', linewidth=2.2, label='Wellhead Pressure (WHP)')
    axes[1].axhline(y=350, color='darkred', linestyle='--', linewidth=1.8, label='Min Safe WHP Constraint (350 psi)')
    axes[1].set_ylabel("WHP (psi)", fontweight='bold')
    axes[1].grid(True, linestyle='--', alpha=0.6)
    axes[1].legend(loc='upper right', framealpha=0.9)
    
    # Panel 3: Flowline Pressure FLP
    axes[2].plot(df['Hour'], df['FLP'], 'darkorange', linewidth=2.2, label='Flowline Pressure (FLP)')
    axes[2].axhline(y=600, color='red', linestyle=':', linewidth=1.5, label='Max Safe FLP Constraint (600 psi)')
    axes[2].set_ylabel("FLP (psi)", fontweight='bold')
    axes[2].grid(True, linestyle='--', alpha=0.6)
    axes[2].legend(loc='upper right', framealpha=0.9)
    
    # Panel 4: Bottom Hole Pressure BHP
    axes[3].plot(df['Hour'], df['BHP'], 'purple', linewidth=2.2, label='Bottom Hole Pressure (BHP)')
    axes[3].axhline(y=2100, color='indigo', linestyle='--', linewidth=1.8, label='Min Safe BHP Constraint (2100 psi)')
    axes[3].set_ylabel("BHP (psi)", fontweight='bold')
    axes[3].grid(True, linestyle='--', alpha=0.6)
    axes[3].legend(loc='upper right', framealpha=0.9)
    
    # Panel 5: Choke Position (%) & Ramp Rate Limit Check
    axes[4].plot(df['Hour'], df['Choke_Position'], 'k-', linewidth=2.5, label='Choke Opening u (%)')
    axes[4].set_ylabel("Choke Position\nu (%)", fontweight='bold')
    axes[4].set_xlabel("Control Interval Time (Hours)", fontweight='bold')
    axes[4].grid(True, linestyle='--', alpha=0.6)
    axes[4].set_ylim(-2, 102)
    
    # Twin axis for choke ramp rate
    ax4_twin = axes[4].twinx()
    ax4_twin.bar(df['Hour'], df['Choke_Ramp'], width=0.4, color='teal', alpha=0.4, label='Choke Move du (%/hr)')
    ax4_twin.axhline(y=5.0, color='crimson', linestyle=':', label='Max Ramp +5%/hr')
    ax4_twin.axhline(y=-5.0, color='crimson', linestyle=':', label='Max Ramp -5%/hr')
    ax4_twin.set_ylabel("Ramp Rate\n(%/hr)", color='teal', fontweight='bold')
    ax4_twin.set_ylim(-6.5, 6.5)
    
    lines_1, labels_1 = axes[4].get_legend_handles_labels()
    lines_2, labels_2 = ax4_twin.get_legend_handles_labels()
    axes[4].legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper right', framealpha=0.9)
    
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.close()
    print(f"Saved scenario plot: {filename}")

def run_all_scenarios():
    """Execute all three benchmark scenarios."""
    print("=== Running Scenario A: Startup to Target ===")
    df_a = simulate_scenario(
        scenario_name="Scenario A",
        target_schedule=120.0,
        initial_choke=0.0,
        total_hours=35
    )
    plot_scenario_results(df_a, "Scenario A (Startup to Target: 0 to 120 bbl/hr)", "scenario_A_startup.png")
    df_a.to_csv("scenario_A_results.csv", index=False)
    
    print("=== Running Scenario B: Target Tracking ===")
    def target_b(t):
        if t < 20:
            return 100.0
        elif t < 40:
            return 150.0
        else:
            return 115.0
            
    df_b = simulate_scenario(
        scenario_name="Scenario B",
        target_schedule=target_b,
        initial_choke=25.0,
        total_hours=60
    )
    plot_scenario_results(df_b, "Scenario B (Target Tracking: 100 -> 150 -> 115 bbl/hr)", "scenario_B_tracking.png")
    df_b.to_csv("scenario_B_results.csv", index=False)
    
    print("=== Running Scenario C: Infeasible Target ===")
    df_c = simulate_scenario(
        scenario_name="Scenario C",
        target_schedule=220.0,  # Requested 220 bbl/hr (Infeasible)
        initial_choke=30.0,
        total_hours=40
    )
    plot_scenario_results(df_c, "Scenario C (Infeasible Target: Requested 220 bbl/hr -> Settles at Max Safe Flow)", "scenario_C_infeasible.png")
    df_c.to_csv("scenario_C_results.csv", index=False)
    
    print("All scenarios completed successfully!")

if __name__ == "__main__":
    run_all_scenarios()
