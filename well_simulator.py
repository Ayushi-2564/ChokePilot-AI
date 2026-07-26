"""
Naturally Flowing Oil Well Simulator
Honeywell Hackathon - Autonomous Production Choke Controller

Simulates process behavior for a single naturally flowing oil well.
Outputs:
  - Oil Flow Rate Q (bbl/hr)
  - Wellhead Pressure WHP (psi)
  - Flowline Pressure FLP (psi)
  - Bottom Hole Pressure BHP (psi)
"""

import numpy as np

class NaturallyFlowingWellSimulator:
    """
    First-principles based dynamic simulator of a single naturally flowing oil well.
    
    Physics Model:
    1. Reservoir Inflow Performance Relationship (IPR):
       BHP = P_res - R_res * Q_ss - R_res2 * Q_ss^2
    2. Tubing Performance Relationship (TPR):
       WHP_ss = BHP_ss - DeltaP_hydrostatic - c_friction * Q_ss^1.85
    3. Production Choke Orifice Flow Equation:
       Q_ss = C_choke * (u / 100)^0.85 * sqrt(max(0, WHP_ss - FLP_ss))
    4. Flowline Pressure (FLP):
       FLP_ss = P_sep + R_flowline * Q_ss^1.75
    5. First-order dynamic lag for liquid column dynamics & pressure wave propagation.
    """
    
    def __init__(self, 
                 P_res=3200.0,       # Reservoir Pressure (psi)
                 P_sep=150.0,        # Separator Pressure (psi)
                 DeltaP_hydro=1200.0,# Tubing Hydrostatic Pressure Drop (psi)
                 R_res=3.5,          # Reservoir Drawdown Coefficient
                 R_res2=0.005,       # Quadratic Inflow Turbulence Coefficient
                 c_friction=0.008,   # Tubing Friction Coefficient
                 C_choke=6.2,        # Choke Capacity Factor
                 R_flowline=0.012,   # Flowline Resistance Coefficient
                 tau_Q=1.5,          # Time constant for Flow Rate (hours)
                 tau_P=1.2,          # Time constant for Pressures (hours)
                 noise_std=0.2,      # Measurement noise standard deviation
                 seed=42):
        
        self.P_res = P_res
        self.P_sep = P_sep
        self.DeltaP_hydro = DeltaP_hydro
        self.R_res = R_res
        self.R_res2 = R_res2
        self.c_friction = c_friction
        self.C_choke = C_choke
        self.R_flowline = R_flowline
        self.tau_Q = tau_Q
        self.tau_P = tau_P
        self.noise_std = noise_std
        
        np.random.seed(seed)
        self.reset()
        
    def reset(self, initial_choke=0.0):
        """Reset well state to initial conditions (shut-in or initial choke)."""
        self.choke_pos = float(np.clip(initial_choke, 0.0, 100.0))
        
        # Calculate initial steady state
        Q_ss, WHP_ss, FLP_ss, BHP_ss = self._steady_state(self.choke_pos)
        
        self.Q = Q_ss
        self.WHP = WHP_ss
        self.FLP = FLP_ss
        self.BHP = BHP_ss
        self.time_step = 0
        return self.Q, self.WHP, self.FLP, self.BHP

    def _steady_state(self, u):
        """Compute steady-state values for a given choke opening u (%) using non-linear equilibrium solver."""
        if u <= 0.1:
            # Shut-in state
            return 0.0, float(self.P_res - self.DeltaP_hydro), float(self.P_sep), float(self.P_res)
            
        # Numerical solution of coupled IPR, TPR, Choke, and Flowline equations
        # Solves Q directly using fixed-point / binary search for Q in [0, 300]
        q_low, q_high = 0.0, 300.0
        for _ in range(50):
            q_mid = (q_low + q_high) / 2.0
            
            # 1. Reservoir Inflow -> BHP
            bhp = self.P_res - self.R_res * q_mid - self.R_res2 * (q_mid**2)
            
            # 2. Tubing Lift -> WHP
            whp = bhp - self.DeltaP_hydro - self.c_friction * (q_mid**1.85)
            
            # 3. Flowline Pressure
            flp = self.P_sep + self.R_flowline * (q_mid**1.75)
            
            # 4. Choke Flow Capacity
            if whp > flp:
                q_choke = self.C_choke * ((u / 100.0)**0.85) * np.sqrt(whp - flp)
            else:
                q_choke = 0.0
                
            if q_choke > q_mid:
                q_low = q_mid
            else:
                q_high = q_mid
                
        Q_ss = (q_low + q_high) / 2.0
        BHP_ss = self.P_res - self.R_res * Q_ss - self.R_res2 * (Q_ss**2)
        WHP_ss = max(self.P_sep, BHP_ss - self.DeltaP_hydro - self.c_friction * (Q_ss**1.85))
        FLP_ss = self.P_sep + self.R_flowline * (Q_ss**1.75)
        
        return Q_ss, WHP_ss, FLP_ss, BHP_ss

    def step(self, choke_position, dt=1.0, add_noise=False):
        """
        Advance simulator by 1 control interval (dt = 1.0 hour).
        
        Args:
            choke_position (float): Desired choke opening u (%) in range [0, 100]
            dt (float): Control interval duration in hours (default 1.0 hr)
            add_noise (bool): Whether to add small process noise
            
        Returns:
            Q (float): Oil flow rate (bbl/hr)
            WHP (float): Wellhead pressure (psi)
            FLP (float): Flowline pressure (psi)
            BHP (float): Bottom hole pressure (psi)
        """
        self.choke_pos = float(np.clip(choke_position, 0.0, 100.0))
        
        # Target steady state at current choke
        Q_ss, WHP_ss, FLP_ss, BHP_ss = self._steady_state(self.choke_pos)
        
        # First order dynamic update (Euler integration)
        alpha_Q = dt / (self.tau_Q + dt)
        alpha_P = dt / (self.tau_P + dt)
        
        self.Q += alpha_Q * (Q_ss - self.Q)
        self.WHP += alpha_P * (WHP_ss - self.WHP)
        self.FLP += alpha_P * (FLP_ss - self.FLP)
        self.BHP += alpha_P * (BHP_ss - self.BHP)
        
        self.time_step += 1
        
        if add_noise:
            n_q = float(np.random.normal(0, self.noise_std))
            n_p = float(np.random.normal(0, self.noise_std * 2.0))
            return max(0.0, float(self.Q + n_q)), float(self.WHP + n_p), float(self.FLP + n_p * 0.5), float(self.BHP + n_p * 0.3)
        
        return float(self.Q), float(self.WHP), float(self.FLP), float(self.BHP)

    def get_steady_state_curve(self, u_range=None):
        """Generate static operating curve for a range of choke positions."""
        if u_range is None:
            u_range = np.linspace(0, 100, 101)
            
        results = {'u': [], 'Q': [], 'WHP': [], 'FLP': [], 'BHP': []}
        for u in u_range:
            q, whp, flp, bhp = self._steady_state(u)
            results['u'].append(u)
            results['Q'].append(q)
            results['WHP'].append(whp)
            results['FLP'].append(flp)
            results['BHP'].append(bhp)
            
        return {k: np.array(v) for k, v in results.items()}


if __name__ == "__main__":
    sim = NaturallyFlowingWellSimulator()
    print("Testing Simulator initialization...")
    q, whp, flp, bhp = sim.step(50.0)
    print(f"Choke 50%: Q={q:.2f} bbl/hr, WHP={whp:.2f} psi, FLP={flp:.2f} psi, BHP={bhp:.2f} psi")
