from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import argparse


plt.style.use("fast")
plt.rcParams["figure.figsize"] = [6.4, 4.0]
plt.rcParams["figure.dpi"] = 300
plt.rcParams["figure.autolayout"] = False
plt.rcParams["figure.subplot.left"] = 0.14
plt.rcParams["figure.subplot.bottom"] = 0.14
plt.rcParams["figure.subplot.right"] = 0.90
plt.rcParams["figure.subplot.top"] = 0.91
plt.rcParams["figure.subplot.wspace"] = 0.20
plt.rcParams["figure.subplot.hspace"] = 0.20

plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams["font.size"] = 16
plt.rcParams["grid.linestyle"] = "--"
plt.rcParams["grid.linewidth"] = 1
plt.rcParams["grid.color"] = "black"

plt.rcParams["legend.frameon"] = True
plt.rcParams["legend.framealpha"] = 1
plt.rcParams["legend.edgecolor"] = "black"
plt.rcParams["legend.fancybox"] = False


def load_gt_csv_pandas(csv_path: Path) -> pd.DataFrame:
    """Load GT CSV as a pandas DataFrame sorted by timestamp."""
    df = pd.read_csv(csv_path)
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df

def interpolate_gt(df: pd.DataFrame, target_ts: float) -> Optional[pd.Series]:
    """
    Interpolate GT data at the given timestamp using linear interpolation.

    Parameters:
        df (pd.DataFrame): GT data sorted by timestamp.
        target_ts (float): Target timestamp for interpolation.

    Returns:
        pd.Series | None: Interpolated row, or None if timestamp is out of range.
    """
    # Ensure the timestamp is within range
    if target_ts < df["timestamp"].iloc[0] or target_ts > df["timestamp"].iloc[-1]:
        return None

    # Find the index of the first timestamp greater than the target
    idx_after = df["timestamp"].searchsorted(target_ts)

    if idx_after == 0 or idx_after >= len(df):
        return None  # Out of bounds (just in case)

    # Get the two rows for interpolation
    row_before = df.iloc[idx_after - 1]
    row_after = df.iloc[idx_after]

    # Calculate interpolation ratio
    t0, t1 = row_before["timestamp"], row_after["timestamp"]
    ratio = (target_ts - t0) / (t1 - t0)

    # Perform linear interpolation
    interpolated = row_before + ratio * (row_after - row_before)
    interpolated["timestamp"] = target_ts  # Set exact timestamp

    # Calculate velocity
    delta_x = row_after["x"] - row_before["x"]
    delta_y = row_after["y"] - row_before["y"]
    delta_t = t1 - t0
    velocity = np.sqrt(delta_x**2 + delta_y**2) / delta_t
    interpolated["vel"] = velocity  # Add velocity to the result

    return interpolated


def plot_xy_series(gt_csv: Path, ekf_csv: Path, rel_ekf_csv: Path, output_dir: Path, slice_step: int = 20):
    fig, ax = plt.subplots(figsize=(4, 4))
    ax.set_axisbelow(True)
    
    rel_df = pd.read_csv(rel_ekf_csv)
    time_s = rel_df["timestamp"].iloc[-1]
    time_e = rel_df["timestamp"].iloc[-1] + 12.5  # 10 seconds after passing
    
    # ekf plot
    ekf_df = pd.read_csv(ekf_csv)

    assert(ekf_df['timestamp'].min() < time_s), f"EKF timestamp {ekf_df['timestamp'].min()} is not less than rel_ekf timestamp {time_s}"
    assert(ekf_df['timestamp'].max() > time_e), f"EKF timestamp {ekf_df['timestamp'].max()} is not greater than rel_ekf timestamp {time_e}"
    ekf_df = ekf_df[(ekf_df["timestamp"] >= time_s) & (ekf_df["timestamp"] <= time_e)]
    ekf_xs = ekf_df["x"].values[::slice_step]
    ekf_ys = ekf_df["y"].values[::slice_step]

    # gt plot
    gt_df = pd.read_csv(gt_csv)
    assert(gt_df['timestamp'].min() < time_s), f"GT timestamp {gt_df['timestamp'].min()} is not less than rel_ekf timestamp {time_s}"
    assert(gt_df['timestamp'].max() > time_e), f"GT timestamp {gt_df['timestamp'].max()} is not greater than rel_ekf timestamp {time_e}"
    
    gt_xs = []
    gt_ys = []
    for timestamp in ekf_df["timestamp"].values[::slice_step]:
        interpolated_row = interpolate_gt(gt_df, timestamp)
        if interpolated_row is not None:
            gt_xs.append(interpolated_row["x"])
            gt_ys.append(interpolated_row["y"])
    
    x0 = gt_xs[0]
    y0 = gt_ys[0]
    gt_xs = [x - x0 for x in gt_xs]
    gt_ys = [y - y0 for y in gt_ys]
    
    ax.scatter(gt_xs, gt_ys, color='tab:orange', label="Ground Truth", s=15, marker='*')

    ekf_xs = [x - x0 for x in ekf_xs]
    ekf_ys = [y - y0 for y in ekf_ys]
    plt.scatter(ekf_xs, ekf_ys, s=15, c='tab:blue', label="Estimated")

    is_legend_first = True
    chi2_val = 5.991
    for P_xx, P_yy, P_xy, x, y in zip(ekf_df["P_xx"].values[::slice_step], ekf_df["P_yy"].values[::slice_step], ekf_df["P_xy"].values[::slice_step], ekf_xs, ekf_ys):
        P = np.array([[P_xx, P_xy], [P_xy, P_yy]])
        w, v = np.linalg.eig(P)
        angle = np.arctan2(v[1, 0], v[0, 0])
        if is_legend_first:
            label = "95% confidence interval"
            is_legend_first = False
        else:
            label = None
        ellipse = plt.matplotlib.patches.Ellipse(
            xy=(x, y),
            width=2 * np.sqrt(chi2_val * w[0]),
            height=2 * np.sqrt(chi2_val * w[1]),
            angle=np.rad2deg(angle),
            edgecolor="tab:blue",
            facecolor="none",
            label=label,
        )
        plt.gca().add_patch(ellipse)

    ax.set_xlabel("East [m]")
    ax.set_ylabel("North [m]")
    # ax.legend()
    ax.grid()
    ax.set_aspect('equal', adjustable='datalim')
    plt.tight_layout()
    plt.savefig(output_dir / f"{ekf_csv.stem}_xy_series.png", dpi=300)
    
    # evaluate RMSE and percentage of inside confidence ellipse
    inside_count = 0
    for _, row in ekf_df.iterrows():
        timestamp = row["timestamp"]
        ekf_x = row["x"]
        ekf_y = row["y"]
        P_xx = row["P_xx"]
        P_yy = row["P_yy"]
        P_xy = row["P_xy"]
        P = np.array([[P_xx, P_xy], [P_xy, P_yy]])
        
        gt_interpolated_row = interpolate_gt(gt_df, timestamp)
        if gt_interpolated_row is None:
            continue
        gt_x = gt_interpolated_row["x"]
        gt_y = gt_interpolated_row["y"]
        
        # Check if inside confidence ellipse
        diff = np.array([[ekf_x - gt_x], [ekf_y - gt_y]])
        chi2_val = 5.991
        if diff.T @ np.linalg.inv(P) @ diff <= chi2_val:
            inside_count += 1
    percentage_inside = (inside_count / len(ekf_df)) * 100
            
    # Calculate RMSE for last timestamp
    last_timestamp = ekf_df["timestamp"].values[-1]
    last_row = ekf_df.iloc[-1]
    last_gt_row = interpolate_gt(gt_df, last_timestamp)
    last_gt_x = last_gt_row["x"]
    last_gt_y = last_gt_row["y"]
    last_ekf_x = last_row["x"]
    last_ekf_y = last_row["y"]
    rmse = np.sqrt((last_ekf_x - last_gt_x) ** 2 + (last_ekf_y - last_gt_y) ** 2)
    
    print(f"RMSE: {rmse:.2f} m")
    print(f"Percentage inside confidence ellipse: {percentage_inside:.2f}%")
    
    last_P_xx = ekf_df["P_xx"].values[-1]
    last_P_yy = ekf_df["P_yy"].values[-1]
    last_P_xy = ekf_df["P_xy"].values[-1]
    last_P = np.array([[last_P_xx, last_P_xy], [last_P_xy, last_P_yy]])
    
    last_w, last_v = np.linalg.eig(last_P)
    print(f"Last covariance eigenvalues: {np.sqrt(last_w * 5.991)}")
    
    # output csv
    output_csv = output_dir / "metric.csv"
    with open(output_csv, "w") as f:
        f.write("rmse,percentage,last_w1,last_w2\n")
        f.write(f"{rmse},{percentage_inside},{np.sqrt(last_w[0] * 5.991)},{np.sqrt(last_w[1] * 5.991)}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Plot XY series from CSV files.")
    parser.add_argument("--idx", type=str, required=True, help="Index for the CSV files.")
    args = parser.parse_args()
    idx = args.idx

    input_dir = Path(f"csv/{idx}")
    output_dir = Path(f"results/{idx}")
    output_dir.mkdir(parents=True, exist_ok=True)

    plot_xy_series(
        gt_csv=input_dir / "cyclist_gt.csv",
        ekf_csv=input_dir / "abs_ekf.csv",
        rel_ekf_csv=input_dir / "rel_ekf.csv",
        output_dir=output_dir,
        slice_step=20
    )
    
