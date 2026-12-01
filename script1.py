########################################################
# Aseel (S) Ali                                        #
# script.py                                            #
# Extra Credit lab                                     #
# Analyzes Sudden Infant Death Syndrome rates          #
# across 100 counties in North Carolina from 1974-1988 #
# Uses Moran's I and LISA to identigy spatial patterns #
# and create two maps showing SIDS rates and clusters  #

import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import libpysal
from libpysal.weights import Queen
import esda

# ----------------
# SETUP
SEED = 2026
nc = gpd.read_file(
    libpysal.examples.get_path("sids2.shp")
).set_crs("EPSG:4267")

nc = nc[["NAME", "BIR74", "SID74", "geometry"]].copy()
print(nc.head())

# ------------------
# PART 1: SIDES RATE
nc["rate74"] = (nc["SID74"] / nc["BIR74"]) * 1000
fig, ax = plt.subplots(figsize=(12, 5))
nc.plot(
    column="rate74",
    scheme="quantiles",
    k=5,
    cmap="Reds",
    legend=True,
    edgecolor="white",
    linewidth=0.5,
    ax=ax,
)
ax.set_title("SIDS Rates in North Carolina, 1974-1978")
ax.set_axis_off()
plt.savefig("Map1_SIDS_Rates.png", dpi=300, bbox_inches="tight")
plt.show()

# -------------
# PART 2: SPATIAL WEIGHTS
w = Queen.from_dataframe(nc, use_index=True)
w.transform = "R"
print("Average number of neighbors:", w.mean_neighbors)

# -------------
# PART 3: MORAN'S I
np.random.seed(SEED)
moran = esda.Moran(nc["rate74"], w)
print("moran's I: ", moran.I)
print("P-value", moran.p_sim)

# ---------------
# PART 4: LISA
lisa = esda.Moran_Local(nc["rate74"], w, seed=SEED)

# Label significant clusters
nc["lisa"] = "Not significant"

nc.loc[(lisa.p_sim < 0.05) & (lisa.q == 1), "lisa"] = "HH"
nc.loc[(lisa.p_sim < 0.05) & (lisa.q == 2), "lisa"] = "LH"
nc.loc[(lisa.p_sim < 0.05) & (lisa.q == 3), "lisa"] = "LL"
nc.loc[(lisa.p_sim < 0.05) & (lisa.q == 4), "lisa"] = "HL"

# Print number of counties in each category
print("\nLISA Cluster Counts:")
print(nc["lisa"].value_counts().reindex(
    ["HH", "LH", "LL", "HL", "Not significant"],
    fill_value=0
))

# Create map 2
colors = {
    "HH": "#d7191c",
    "LH": "#abb9e9",
    "LL": "#2c7bb6",
    "HL": "#fdae61",
    "Not significant": "#eeeeee"
}
fig, ax = plt.subplots(figsize=(12, 5))
nc.plot(
    color =nc["lisa"].map(colors),
    edgecolor="white",
    linewidth=0.5,
    ax=ax,
)
counts = nc["lisa"].value_counts()

handles = [
    Patch(
        facecolor=c,
        edgecolor="#999999",
        label=f"{k}({counts.get(k, 0)})",
    )
    for k, c in colors.items()
]

ax.legend(handles=handles, title="LISA Cluster", loc="lower right")

ax.set_title("LISA Clusters of SIDS Rates in North Carolina")
ax.set_axis_off()

plt.savefig("Map2_LISA_Clusters.png", dpi=300, bbox_inches="tight")

# Print all significant counties
print("\nSignificant Counties:")
print(
    nc.loc[lisa.p_sim < 0.05, ["NAME", "lisa", "rate74"]]
    .to_string(index=False)
)
