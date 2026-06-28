import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import json
import argparse
import logging
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from wkb_propulsion import (
    ionization_eV,
    compute_wkb_tunneling,
    compute_isp_gain,
    compute_thermal_field_emission,
    thrusters
)

def main():
    parser = argparse.ArgumentParser(description="WKB Ion Propulsion Simulation CLI")
    parser.add_argument("--barrier-width-angstrom", type=float, default=0.5, help="Barrier width in Angstroms")
    parser.add_argument("--energy-pct", type=float, default=80.0, help="Electron energy as % of barrier height")
    parser.add_argument("--delta-eta", type=float, default=0.10, help="Efficiency boost delta")
    parser.add_argument("--barrier-type", type=str, default="schottky", 
                        choices=["rectangular", "triangular", "parabolic", "schottky"],
                        help="Barrier potential shape")
    parser.add_argument("--field-ext", type=float, default=1.5e8, help="External electric field in V/m")
    parser.add_argument("--output-json", type=str, default="output/propulsion_results.json", help="Path to save output results")
    parser.add_argument("--no-plots", action="store_true", help="Disable plotting")
    args = parser.parse_args()
    
    logger.info("Initializing WKB Ion Propulsion Simulator...")
    e_fac = args.energy_pct / 100.0
    d_bar = args.barrier_width_angstrom * 1e-10
    
    # Perform baseline modeling
    tunneling_results = {}
    for element in ionization_eV:
        logger.info(f"Computing WKB tunneling for {element}...")
        t_res = compute_wkb_tunneling(
            element, E_fac=e_fac, d_bar=d_bar, 
            barrier_type=args.barrier_type, F_ext=args.field_ext
        )
        tunneling_results[element] = t_res
        
    logger.info("Computing Isp gains...")
    isp_results = compute_isp_gain(delta_eta=args.delta_eta)
    logger.info(f"  Isp Gain: {isp_results['gain_pct']}%")
    
    # Perform electric field sweep for Xenon to show scientific capability
    logger.info("Performing electric field sweep for Xenon...")
    fields = np.logspace(6, 9.5, 50)
    xe_field_sweep = []
    for f in fields:
        t_res = compute_wkb_tunneling(
            "Xenon (Xe)", E_fac=e_fac, d_bar=d_bar, 
            barrier_type=args.barrier_type, F_ext=f
        )
        xe_field_sweep.append(t_res["T_WKB"])
        
    # Perform barrier width sweep for Xenon
    widths = np.linspace(0.1e-10, 2.0e-10, 50)
    xe_width_sweep = []
    for w in widths:
        t_res = compute_wkb_tunneling(
            "Xenon (Xe)", E_fac=e_fac, d_bar=w, 
            barrier_type=args.barrier_type, F_ext=args.field_ext
        )
        xe_width_sweep.append(t_res["T_WKB"])
        
    # Perform temperature sweep for Murphy-Good thermal-field emission
    logger.info("Performing temperature sweep for Xenon thermal-field emission...")
    temps = np.linspace(100.0, 1500.0, 30)
    xe_temp_sweep = []
    for t in temps:
        j_val = compute_thermal_field_emission("Xenon (Xe)", F_ext=args.field_ext, T=t, d_bar=d_bar)
        xe_temp_sweep.append(j_val)
        
    results = {
        "parameters": {
            "barrier_width_angstrom": args.barrier_width_angstrom,
            "energy_pct": args.energy_pct,
            "delta_eta": args.delta_eta,
            "barrier_type": args.barrier_type,
            "field_ext": args.field_ext
        },
        "tunneling": tunneling_results,
        "isp_gain": isp_results,
        "sweeps": {
            "xe_fields_V_m": fields.tolist(),
            "xe_tunneling_vs_field": xe_field_sweep,
            "xe_widths_m": widths.tolist(),
            "xe_tunneling_vs_width": xe_width_sweep,
            "xe_temperatures_K": temps.tolist(),
            "xe_current_density_vs_temp": xe_temp_sweep
        },
        "benchmarks": thrusters
    }
    
    os.makedirs(os.path.dirname(args.output_json), exist_ok=True)
    with open(args.output_json, 'w') as f:
        json.dump(results, f, indent=2)
    logger.info(f"Results saved to {args.output_json}")
    
    if not args.no_plots:
        fig, axes = plt.subplots(1, 4, figsize=(24, 5))
        
        # 1. Tunneling Probability vs. Barrier Width Sweep
        ax = axes[0]
        ax.plot(widths * 1e10, xe_width_sweep, label="Xenon sweep", color="blue", linewidth=2.0)
        ax.set_yscale('log')
        ax.set_xlabel("Barrier Width (Angstroms)")
        ax.set_ylabel("WKB Tunneling Probability")
        ax.set_title(f"Xenon Tunneling vs Width ({args.barrier_type})")
        ax.grid(True, which="both", linestyle="--", alpha=0.5)
        ax.legend()
        
        # 2. Tunneling Probability vs. Electric Field Sweep
        ax = axes[1]
        ax.plot(fields, xe_field_sweep, label="Xenon sweep", color="purple", linewidth=2.0)
        ax.set_xscale('log')
        ax.set_yscale('log')
        ax.set_xlabel("Electric Field (V/m)")
        ax.set_ylabel("WKB Tunneling Probability")
        ax.set_title("Xenon Tunneling vs Electric Field")
        ax.grid(True, which="both", linestyle="--", alpha=0.5)
        ax.legend()
        
        # 3. Murphy-Good Thermal-Field Emission Sweep
        ax = axes[2]
        ax.plot(temps, xe_temp_sweep, label="Murphy-Good J", color="orange", linewidth=2.0)
        ax.set_yscale('log')
        ax.set_xlabel("Temperature (K)")
        ax.set_ylabel("Current Density J (A/m^2)")
        ax.set_title("Thermal-Field Emission vs Temperature")
        ax.grid(True, which="both", linestyle="--", alpha=0.5)
        ax.legend()
        
        # 4. Isp Benchmarks Comparison
        ax = axes[3]
        t_names = list(thrusters.keys())
        t_isp = [thrusters[k]["Isp_s"] for k in t_names]
        colors = ["salmon" if "this study" not in k else "lightgreen" for k in t_names]
        ax.barh(t_names, t_isp, color=colors, edgecolor='black')
        ax.set_xlabel("Specific Impulse (s)")
        ax.set_title("Isp Benchmarks Comparison")
        ax.grid(True, axis="x", linestyle="--", alpha=0.5)
        
        plt.tight_layout()
        plot_path = args.output_json.replace('.json', '_plots.png')
        plt.savefig(plot_path, dpi=150)
        plt.close()
        logger.info(f"High-fidelity plots saved to {plot_path}")

if __name__ == "__main__":
    main()

