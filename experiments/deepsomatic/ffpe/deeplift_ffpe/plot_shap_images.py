import matplotlib.pyplot as plt
import shap


import numpy as np

for i in range(1):
    npz = np.load(f"shap_batch0_subbatch{i}.npz")
    explanation = shap.Explanation(
        npz["values"],
        npz["base_values"],
        npz["data"],
    )
    print(f"Batch {i} loaded")

    # jth feature channel
    for j in range(8):
        shap.plots.image(explanation[..., j:j+1], show=False)
        fig = plt.gcf()
        fig.savefig(f"shap_batch{i}_feat{j}.png", dpi=300, bbox_inches="tight")
        plt.close(fig)
