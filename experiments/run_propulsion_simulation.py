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
    thrusters
)

def main():
    parser = argparse.ArgumentParser(description="WKB Ion Propulsion Simulation CLI")
    parser.add_argument("--barrier-width-angstrom", type=float, default=0.5, help="Barrier width in Angstroms")
    parser.add_argument("--energy-pct", type=float, default=80.0, help="Electron energy as % of barrier height")
    parser.add_argument("--delta-eta", type=float, default=0.10, help="Efficiency boost delta")
    parser.add_argument("--output-json", type=str, default="output/propulsion_results.json", help="Path to save output results")
    parser.add_argument("--no-plots", action="store_true", help="Disable plotting")
    args = parser.parse_args()
    
    logger.info("Starting WKB Propulsion Simulation...")
    
    d_bar = args.barrier_width_angstrom * 1e-10
    e_fac = args.energy_pct / 100.0
    
    logger.info("Computing WKB tunneling probability...")
    tunneling_results = {}
    for elem in ionization_eV.keys():
        t_res = compute_wkb_tunneling(elem, E_fac=e_fac, d_bar=d_bar)
        tunneling_results[elem] = t_res
        logger.info(f"  {elem}: T_WKB = {t_res['T_WKB']:.3e}")
        
    logger.info("Computing Isp gains...")
    isp_results = compute_isp_gain(delta_eta=args.delta_eta)
    logger.info(f"  Isp Gain: {isp_results['gain_pct']}%")
    
    results = {
        "parameters": {
            "barrier_width_angstrom": args.barrier_width_angstrom,
            "energy_pct": args.energy_pct,
            "delta_eta": args.delta_eta
        },
        "tunneling": tunneling_results,
        "isp_gain": isp_results,
        "benchmarks": thrusters
    }
    
    os.makedirs(os.path.dirname(args.output_json), exist_ok=True)
    with open(args.output_json, 'w') as f:
        json.dump(results, f, indent=2)
    logger.info(f"Results saved to {args.output_json}")
    
    if not args.no_plots:
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        
        # 1. Tunneling Probability
        ax = axes[0]
        elems = list(tunneling_results.keys())
        probs = [tunneling_results[el]["T_WKB"] for el in elems]
        ax.bar(elems, probs, color='skyblue', edgecolor='black')
        ax.set_yscale('log')
        ax.set_ylabel("WKB Tunneling Probability")
        ax.set_title("WKB Probability per Propellant")
        
        # 2. Isp Comparison
        ax = axes[1]
        t_names = list(thrusters.keys())
        t_isp = [thrusters[k]["Isp_s"] for k in t_names]
        ax.barh(t_names, t_isp, color='salmon', edgecolor='black')
        ax.set_xlabel("Specific Impulse (s)")
        ax.set_title("Isp Benchmarks")
        
        plt.tight_layout()
        plot_path = args.output_json.replace('.json', '_plots.png')
        plt.savefig(plot_path, dpi=150)
        plt.close()
        logger.info(f"Plots saved to {plot_path}")

if __name__ == "__main__":
    main()
