import pandas as pd
import matplotlib.pyplot as plt
import numpy as np  # Add this import for standard deviation calculations
from pathlib import Path
from typing import List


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


def plot_errorbar_barplots_from_csvs(csv_files: List[Path]):
    """
    Load multiple CSV files from a directory and plot barplots with error bars
    for the columns: 'rmse', 'percentage', 'last_w1', 'last_w2'.

    Parameters:
    csv_files (List[Path]): List of paths to the CSV files.
    """
    # Define the target columns
    columns = ['rmse', 'percentage', 'last_w1', 'last_w2']
    data: dict[str, List[float]] = {col: [] for col in columns}

    # Read each CSV and collect the data
    for file in csv_files:
        df = pd.read_csv(file)
        for col in columns:
            if col in df.columns:
                data[col].extend(df[col].values.tolist())

    # Generate and save a barplot with error bars for each column
    for col in columns:
        values = np.array(data[col])
        mean = np.mean(values)
        std = np.std(values)

        fig, ax = plt.subplots(figsize=(3, 4))
        ax.bar([col], [mean], yerr=[std], capsize=5, color='skyblue', edgecolor='black', width=0.5)

        ax.set_title(f"Barplot of {col}")
        ax.set_ylabel(col)

        # Format y-axis ticks to one decimal place
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.1f}"))

        ax.grid(True)

        ax.set_ylim(0, None)

        # Save the plot
        output_path = f"{col}_barplot.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=300)
        plt.close()
    
    # Print the summary statistics
    for col in columns:
        print(f"Summary statistics for {col}:")
        print(pd.Series(data[col]).describe())
        print("\n")


if __name__ == "__main__":
    csv_files = [
        Path("result/005/metric.csv"),
        Path("result/006/metric.csv"),
        Path("result/008/metric.csv"),
        Path("result/009/metric.csv"),
        Path("result/011/metric.csv"),
    ]
    plot_errorbar_barplots_from_csvs(csv_files)
