#!/usr/bin/env python3
"""
Tract Visualizer quick start
============================

Examples of the TractVisualizer Python interface. Figures are written to
results/quickstart/ under the folder you run the script from.

In the container, from any folder on your machine:

    docker run --rm -v "$PWD":/work tract-plotter \
        python /opt/tract_plotter/examples/quickstart.py

From a clone of the repository, with DSI Studio installed:

    python examples/quickstart.py

Atlas folders
-------------
- autotrack_2026: left_hem/, right_hem/, and bilateral/ with .tt.gz files named like
  ICBM152_adult.Association_InferiorLongitudinalFasciculusL.tt.gz, and the
  template ICBM152_adult.fib.gz.
- autotrack_2022: left_hem/ and right_hem/ with .trk.gz files named like AF_L.trk.gz,
  and the template HCP1065.1mm.fib.gz.

Tract names are short names made from the file names, the same way in both atlases
(InferiorLongitudinalFasciculusL -> ILF_L, AF_L -> AF_L). Leave off _L or _R for both
hemispheres. docker run --rm tract-plotter list-tracts prints every name.
"""

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from tract_visualizer import TractVisualizer, resolve_atlas_dir

# ------------------------------------------------------------
# Paths
# ------------------------------------------------------------
# resolve_atlas_dir uses data/<atlas> under root_dir when it exists, and the
# copy inside the container otherwise.
root_dir = os.getcwd()
output_dir = os.path.join(root_dir, 'results', 'quickstart')

# True: autotrack_2026 (ICBM152 adult). False: autotrack_2022 (HCP1065).
USE_2026_ATLAS = True

if USE_2026_ATLAS:
    trk_dir = resolve_atlas_dir(root_dir, 'autotrack_2026')
    fib_file = os.path.join(trk_dir, 'ICBM152_adult.fib.gz')
else:
    trk_dir = resolve_atlas_dir(root_dir, 'autotrack_2022')
    fib_file = os.path.join(trk_dir, 'HCP1065.1mm.fib.gz')

# ------------------------------------------------------------
# Set up the visualizer
# ------------------------------------------------------------
viz = TractVisualizer(
    root_dir=root_dir,
    trk_dir=trk_dir,
    fib_file=fib_file,
    output_dir=output_dir,
)

# ------------------------------------------------------------
# See which tracts are available
# ------------------------------------------------------------
available_tracts = viz.get_available_tracts()
print(f"Available tracts: {len(available_tracts)}")
for long_name in available_tracts:
    print(f"  {long_name} -> {viz._canonical_to_short_name(long_name)}")

# Check names before plotting. 'weird_name' is reported as invalid.
print(viz.validate_tract_names(['ILF_L', 'AF_L', 'weird_name']))

# ------------------------------------------------------------
# EXAMPLE 1: One color for a list of tracts
# ------------------------------------------------------------
# Default plot_mode is 'iterative': one image per tract, lateral view.
viz.visualize_tracts(
    tract_list=['ILF_L', 'AF_L'],
    single_color='steelblue',
    output_name='ex1_steelblue',
    colorbar=True,
)

# A name without _L or _R selects both hemispheres. 'all_tracts' draws them in one figure.
viz.visualize_tracts(
    tract_list=['ILF', 'AF'],
    single_color='steelblue',
    plot_mode='all_tracts',
    output_name='ex1_steelblue_bilateral',
    colorbar=True,
)

# ------------------------------------------------------------
# EXAMPLE 2: A color of your choice for each tract
# ------------------------------------------------------------
# One entry in single_color per entry in tract_list: names, hex codes, or RGB tuples.
viz.visualize_tracts(
    tract_list=['ILF', 'AF', 'UF'],
    single_color=['#4E79A7', 'darkorange', (89, 161, 79)],
    plot_mode='all_tracts',
    output_name='ex2_own_colors',
    colorbar=True,
)

# ------------------------------------------------------------
# EXAMPLE 3: Color tracts by your own numbers
# ------------------------------------------------------------
# Usually you would read this table from a file: pd.read_csv('my_metrics.csv')
my_data = pd.DataFrame({
    'Tract_Short_Name': ['ILF_L', 'AF_L', 'UF_L', 'IFOF_L'],
    'My_Metric': [0.8, 0.3, 0.6, 0.4],
})

# One image per tract, lateral view.
viz.visualize_tracts(
    tract_df=my_data,
    values_column='My_Metric',
    plot_mode='iterative',
    color_scheme='viridis',
    output_name='ex3_per_tract',
    colorbar=True,
)

# One image per tract, lateral and medial views stacked.
viz.visualize_tracts(
    tract_df=my_data,
    values_column='My_Metric',
    plot_mode='iterative',
    color_scheme='viridis',
    grid_orientation='vertical',  # or 'horizontal'
    output_name='ex3_per_tract_grid',
    colorbar=True,
)

# All tracts in the table in one figure.
viz.visualize_tracts(
    tract_df=my_data,
    values_column='My_Metric',
    plot_mode='all_tracts',
    color_scheme='viridis',
    output_name='ex3_all_tracts',
    colorbar=True,
)

# ------------------------------------------------------------
# EXAMPLE 4: Every tract, with colors you computed yourself
# ------------------------------------------------------------
rng = np.random.default_rng(0)
all_tracts_data = pd.DataFrame({
    'Tract_Short_Name': available_tracts,
    'My_Metric': rng.random(len(available_tracts)),
})
all_tracts_data = all_tracts_data.sort_values(by='My_Metric', ascending=False).reset_index(drop=True)

# Colors are computed after sorting, so each row keeps the color of its value.
cmap = plt.colormaps['magma']
min_val, max_val = all_tracts_data['My_Metric'].min(), all_tracts_data['My_Metric'].max()
normalized_values = (all_tracts_data['My_Metric'] - min_val) / (max_val - min_val)
# RGB tuples in 0-1. Matplotlib color names or hex codes work too.
all_tracts_data['Colors'] = [cmap(val)[:3] for val in normalized_values]

viz.visualize_tracts(
    tract_df=all_tracts_data,
    tract_name_column='Tract_Short_Name',
    values_column='My_Metric',
    color_column='Colors',
    plot_mode='all_tracts',
    output_name='ex4_all_tracts_custom_colors',
    colorbar=True,
)

# ------------------------------------------------------------
# EXAMPLE 5: Gradient plot of a few tracts, ordered by value
# ------------------------------------------------------------
viz.visualize_tracts(
    tract_df=all_tracts_data,
    values_column='My_Metric',
    tract_gradient_plot=True,
    gradient_n_tracts=4,  # 4 evenly spaced tracts along My_Metric
    color_scheme='viridis',
    output_name='ex5_gradient',
    colorbar=True,
)

print(f"Figures are in {output_dir}")
