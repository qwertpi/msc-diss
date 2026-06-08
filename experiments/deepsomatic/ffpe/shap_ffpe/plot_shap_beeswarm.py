import matplotlib.pyplot as plt
import numpy as np
import shap

for i in range(3):
    npz = np.load(f"shap_batch0_subbatch{i}.npz", allow_pickle=True)
    explanation = shap.Explanation(
        # Fold pixels into samples
        npz["values"].reshape((-1, npz["values"].shape[-1])),
        npz["base_values"],
        npz["data"].reshape((-1, npz["data"].shape[-1])),
    )
    print(f"Batch {i} loaded")
    shap.plots.beeswarm(explanation, show=False)
    fig = plt.gcf()
    fig.savefig(f"shap_batch{i}_beeswarm.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
