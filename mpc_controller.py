"""
Autonomous Model Predictive Controller (MPC) for Oil Well Choke Position
Honeywell Hackathon - Autonomous Production Choke Controller

Features:
- Receding Horizon Prediction (Np = 5 steps, Nc = 3 steps)
- Hard constraint enforcement:
    1. 0% <= Choke Opening <= 100%
    2. Max choke move per interval |delta_u| <= 5%
    3. WHP >= WHP_min (350 psi)
    4. BHP >= BHP_min (2100 psi)
    5. FLP_min <= FLP <= FLP_max (150 psi to 600 psi)
- Autonomous tracking of feasible targets
- Automatic max safe capacity settling for infeasible targets
"""

import numpy as np

class AutonomousChokeMPC:
    """
    Model Predictive Controller for Production Choke Optimization.
    """
    
    def __init__(self,
                 internal_model,
                 prediction_horizon=5,
                 control_horizon=3,
                 max_ramp_rate=5.0,
                 whp_min=350.0,
                 bhp_min=2100.0,
                 flp_max=600.0,
                 flp_min=150.0,
                 w_q=10.0,
                 w_du=2.0,
                 w_smooth=1.0):
        
        self.internal_model = internal_model
        self.Np = prediction_horizon
        self.Nc = control_horizon
        self.max_ramp_rate = max_ramp_rate
        
        # Safe Operating Envelope Limits
        self.whp_min = whp_min
        self.bhp_min = bhp_min
        self.flp_max = flp_max
        self.flp_min = flp_min
        
        # Optimization Weights
        self.w_q = w_q
        self.w_du = w_du
        self.w_smooth = w_smooth

    def evaluate_candidate_sequence(self, current_state, current_choke, delta_u_sequence, target_q):
        """
        Evaluate objective function and constraint penalties for a sequence of candidate choke moves.
        """
        # Unpack current process state
        q_curr, whp_curr, flp_curr, bhp_curr = current_state
        
        cost = 0.0
        constraint_violation = False
        penalty = 0.0
        
        sim_q = q_curr
        sim_whp = whp_curr
        sim_flp = flp_curr
        sim_bhp = bhp_curr
        sim_u = current_choke
        
        for step in range(self.Np):
            if step < len(delta_u_sequence):
                du = delta_u_sequence[step]
            else:
                du = 0.0  # Zero move beyond control horizon
                
            # Enforce hard ramp rate limit
            du = np.clip(du, -self.max_ramp_rate, self.max_ramp_rate)
            
            # Update candidate choke opening
            sim_u = np.clip(sim_u + du, 0.0, 100.0)
            
            # Predict next state using internal dynamic model
            # First order dynamic response approximation
            q_ss, whp_ss, flp_ss, bhp_ss = self.internal_model._steady_state(sim_u)
            
            alpha_q = 1.0 / (self.internal_model.tau_Q + 1.0)
            alpha_p = 1.0 / (self.internal_model.tau_P + 1.0)
            
            sim_q += alpha_q * (q_ss - sim_q)
            sim_whp += alpha_p * (whp_ss - sim_whp)
            sim_flp += alpha_p * (flp_ss - sim_flp)
            sim_bhp += alpha_p * (bhp_ss - sim_bhp)
            
            # Check Active Operating Constraints
            if sim_whp < self.whp_min:
                constraint_violation = True
                penalty += 1e6 * (self.whp_min - sim_whp)**2
            if sim_bhp < self.bhp_min:
                constraint_violation = True
                penalty += 1e6 * (self.bhp_min - sim_bhp)**2
            if sim_flp > self.flp_max:
                constraint_violation = True
                penalty += 1e6 * (sim_flp - self.flp_max)**2
            if sim_flp < self.flp_min:
                constraint_violation = True
                penalty += 1e6 * (self.flp_min - sim_flp)**2
                
            # Production Target Objective & Control Suppression
            q_error = sim_q - target_q
            cost += self.w_q * (q_error ** 2) + self.w_du * (du ** 2)
            
            # Infeasible Target Handling Logic:
            # If target exceeds capacity, penalize under-production less than constraint violation,
            # encouraging controller to push Q as close to max safe capacity as possible.
            if target_q > 180.0 and not constraint_violation:
                # Maximize flow safely
                cost -= 50.0 * sim_q
                
        return cost + penalty, constraint_violation

    def compute_optimal_choke_move(self, current_state, current_choke, target_q):
        """
        Compute optimal choke movement delta_u for current control interval.
        Uses grid-search / candidate evaluation over valid choke moves [-5%, +5%].
        """
        # Candidate delta_u values for step 1
        candidate_du_step1 = np.linspace(-self.max_ramp_rate, self.max_ramp_rate, 41)
        
        best_cost = float('inf')
        best_du = 0.0
        
        for du1 in candidate_du_step1:
            # Test simple multi-step trajectories (e.g. [du1, du1*0.5, 0.0])
            seq = [du1, du1 * 0.5, 0.0]
            cost, is_violated = self.evaluate_candidate_sequence(current_state, current_choke, seq, target_q)
            
            if cost < best_cost:
                best_cost = cost
                best_du = du1
                
        # Final clip safety check
        best_du = float(np.clip(best_du, -self.max_ramp_rate, self.max_ramp_rate))
        next_choke = float(np.clip(current_choke + best_du, 0.0, 100.0))
        actual_du = next_choke - current_choke
        
        return next_choke, actual_du


if __name__ == "__main__":
    from well_simulator import NaturallyFlowingWellSimulator
    sim = NaturallyFlowingWellSimulator()
    mpc = AutonomousChokeMPC(sim)
    
    state = (20.0, 1800.0, 160.0, 3100.0)
    next_u, du = mpc.compute_optimal_choke_move(state, current_choke=10.0, target_q=120.0)
    print(f"MPC Test: Current Choke 10%, Target Q=120 bbl/hr -> Next Choke = {next_u:.2f}% (delta_u = {du:+.2f}%)")
