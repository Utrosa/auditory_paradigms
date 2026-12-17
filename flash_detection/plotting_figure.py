#! /usr/bin/env python
# Time-stamp: <15-12-2026 m.utrosa@bcbl.eu>
# conda activate expyriment
'''
Visualize the relationships between variables that define trials.
- size of timing/frequency deviants [msec]
- location of timing/frequency deviants [tone idx]
- visual flash occurrence and repetition [flash_rep]
- frequency standard

Plots several `countplots` on the same figure for a set of variables.
Returns one figure.
'''

# 01. PREPARATION ---------------------------------------------------------------------------------
import matplotlib.pyplot as plt
from pathlib import Path
import seaborn as sns
import pandas as pd
import numpy as np
import math
import ast

# 02. DEFINE THE FUNCTION -------------------------------------------------------------------------
def plot_count(df, title, x_names, x_label, y_name, y_order, y_label, y_group=None, save_as=None, show=False, max_cols=7, rect=(0,0,1,1), fig_n=3.5, barve=False):
    '''
    Plots count plots. These can be thought of as histograms of "y_name" 
    for every unique value of x_names, where "y_name" and "x_names" are
    categorical variables. "y_group" is the grouping variable (hue).
    '''
    # --------- 01. Calculate layout --------- 
    # For each column given in x_names, flatten the values, drop NaNs,
    # select unique values only, sort in ascending order, and turn to a list.
    uniques = {
        col: list(sorted(df[col].explode().dropna().unique()))
        for col in x_names
    }

    # Calculate the number of rows needed for each variable
    rows_per_var = {x: math.ceil(len(vals) / max_cols) for x, vals in uniques.items()}
    total_rows = sum(rows_per_var.values())

    # Determine the maximum width (columns)
    n_cols = min(max_cols, max(len(v) for v in uniques.values()))

    # --------- 02. Set up the grid and theme --------- 
    fig, axes = plt.subplots(
        total_rows,
        n_cols,
        figsize=(n_cols * fig_n, total_rows * fig_n + 0.5),
        sharex="row",
        sharey="row"
    )

    # Allow plotting only one parameter
    # Non-array inputs are converted to arrays.
    # Arrays that already have two or more dimensions are preserved.
    axes = np.atleast_2d(axes)

    sns.set_theme(style="white", font="sans-serif")
    if y_group:
        palettes = ["blend:#7AB,#EDA", "flare", "ch:s=.25,rot=-.25"]
    else:
        if not barve:
            colors = sns.color_palette("pastel", len(x_names))
        elif barve:
            colors = sns.color_palette(barve, len(x_names))
    # --------- 03. Plot --------- 
    row_offset = 0

    for i, x in enumerate(x_names):
        vals = uniques[x]
        n_rows = rows_per_var[x]

        # Select color / palette
        if y_group:
            palette = palettes[i % len(palettes)]
        else:
            color = colors[i % len(colors)]

        for r in range(n_rows):
            row = row_offset + r

            # Slice values for this row
            chunk = vals[r * max_cols:(r + 1) * max_cols]

            for c, val in enumerate(chunk):
                ax = axes[row, c]

                # Calculate the distributions
                subset = df[df[x] == val]
                if y_group:
                    sns.countplot(
                        data=subset,
                        x=y_name,
                        order=order,
                        hue=y_group,
                        palette=palette,
                        ax=ax
                    )
                else:
                    sns.countplot(
                        data=subset,
                        x=y_name,
                        order=order,
                        color=color,
                        ax=ax
                    )

                ax.set_title(f"{x}: {val}", fontsize=11, weight="bold")
                ax.set_xlabel("")
                ax.set_ylabel("")

                # Add a single legend to the figure
                if y_group:
                    if val == vals[-1]:
                        ax.legend(
                            fontsize=11,
                            title_fontsize=11,
                            loc='center left',
                            bbox_to_anchor=(1.05, 0.5)
                        )
                    else:
                        if ax.get_legend():
                            ax.get_legend().remove()

                ax.tick_params(
                    axis="x",
                    which="both",
                    bottom=True,
                    top=False,
                    labelbottom=True,
                    labelsize=8,
                    rotation=90
                )
                ax.tick_params(
                    axis="y",
                    which="both",
                    left=True,
                    right=False,
                    labelleft=True,
                    labelsize=8
                )

            # Remove unused subplots in this row
            for c in range(len(chunk), n_cols):
                axes[row, c].axis('off')

        # Move row offset AFTER processing this variable
        row_offset += n_rows

    # Global
    fig.supxlabel(x_label, fontsize=12, weight="bold", va="bottom")
    fig.supylabel(y_label, fontsize=12, weight="bold", ha="left")
    fig.suptitle(title, fontsize=12, weight="bold")
    sns.despine()

    # Adjust size
    # fig.subplots_adjust(right=0.80, left=0.07, top=0.93, bottom=0.08)
    if y_group:
        fig.subplots_adjust(right=0.80, left=0.07, top=0.93, bottom=0.08)
    else:
        plt.tight_layout(rect=rect)

    # Optionally save
    if save_as:
        fig.savefig(save_as, dpi=300)
        print(f"\nFigure saved to: {save_as}")

    # Optionally show
    if show:
        plt.show()

    # Close, so it's not in memory
    fig.clear()
    plt.close(fig)

# 03. CREATE FIGURES -----------------------------------------------------------------------------
dataDir = Path('/home/mutrosa/Documents/projects/auditory_paradigms/flash_detection/tests')
modes = ["timing", "pitch"]

# DEVIANTS | BASE FREQ, RUN IDX
for mode in modes:
    if mode == "timing":
        x_label = "Timing Deviants [msec]"
    elif mode == "pitch":
        x_label = "Pitch Deviants [semitones]"

    # Specify the filenames
    # for idx in range(150, 300):
    #     i = idx + 1
    i = 1
    filename = f'exp_parameter_combo-{i:003d}.csv'

    # Load the csv with trials
    df_raw = pd.read_csv(dataDir / filename)
    print("The loaded dataframe:\n")
    print(df_raw.head())

    # Remove rows with standard tones (dev == NaN)
    df_trials = df_raw.dropna(subset=['dev'])
    print("\nWithout standard tones:\n")
    print(df_trials.head())

    # Subset the dataframe for deviant category
    df_mode = df_trials[df_trials['dev_cat'] == mode].copy()
    if mode == "pitch":
        df_mode[['dev', 'dev_abs']] = df_mode[['dev', 'dev_abs']].round(3)
    elif mode == "timing":
        df_mode[['dev', 'dev_abs']] = df_mode[['dev', 'dev_abs']].astype(int)
    print(f"\n{mode} only:\n")
    print(df_mode.head())

    # Negative vs Positive
    params = ['base_freq', 'run_idx']
    order  = sorted(df_mode['dev'].unique())
    plot_count(
        df=df_mode,
        title=f"Distribution of {mode} deviants | combo-{i:003d}",
        x_names=params,
        x_label=x_label,
        y_name='dev',
        y_order=order,
        y_label="Count",
        save_as=f"tests/combo-{i:003d}_{mode}-dir.png",
        show=False,
        max_cols=5,
        rect=(0.02, 0, 0.93, 0.98), # left, bottom, right, top
        barve="viridis"
    )

    # Absolute
    params = ['base_freq', 'run_idx']
    order  = sorted(df_mode['dev_abs'].unique())
    plot_count(
        df=df_mode,
        title=f"Distribution of {mode} deviants | combo-{i:003d}",
        x_names=params,
        x_label=x_label,
        y_name='dev_abs',
        y_order=order,
        y_label="Count",
        save_as=f"tests/combo-{i:003d}_{mode}-abs.png",
        show=False,
        max_cols=5,
        rect=(0.02, 0, 0.93, 0.98), # left, bottom, right, top
        barve="viridis"
    )

# FLASH REP | BASE FREQ, RUN IDX
df_flash = df_raw[df_raw['flash_rep'].notna()].copy()
params = ['base_freq', 'run_idx']
order  = sorted(df_flash['flash_rep'].unique())
plot_count(
    df=df_flash,
    title=f"Distribution of flash variables | combo-{i:003d}",
    x_names=params,
    x_label="",
    y_name='flash_rep',
    y_order=order,
    y_label="Count",
    save_as=f"tests/combo-{i:003d}_flash-rep.png",
    show=False,
    max_cols=5,
    rect=(0.02, 0, 0.93, 0.98), # left, bottom, right, top
    barve="viridis"
)

# FLASH ISI | BASE FREQ, RUN IDX
df_flash = df_raw[df_raw['flash_isi'].notna()].copy()
params = ['base_freq', 'run_idx']
order  = sorted(df_flash['flash_isi'].unique())
plot_count(
    df=df_flash,
    title=f"Distribution of flash variables | combo-{i:003d}",
    x_names=params,
    x_label="",
    y_name='flash_isi',
    y_order=order,
    y_label="Count",
    save_as=f"tests/combo-{i:003d}_flash-isi.png",
    show=False,
    max_cols=5,
    rect=(0.02, 0, 0.93, 0.98), # left, bottom, right, top
    barve="viridis"
)