import matplotlib.pyplot as plt

import bits

def sv_availability(raw_df, fig=None, ax=None):
    if fig is None or ax is None:
        fig = plt.figure("Available satellites")
        ax = fig.add_subplot()

    if "time" not in raw_df.columns or "gnss_id" not in raw_df.columns or "sv_id" not in raw_df.columns:
        return fig, ax

    for gnss_id in raw_df["gnss_id"].unique():
        const_df = raw_df[raw_df["gnss_id"] == gnss_id]
        ax.scatter(const_df["time"], const_df["sv_id"], s=0.5)

    return fig, ax

