import matplotlib.pyplot as plt
import numpy as np
import shap

PREDICTION_TO_STRING = ["No Variant", "Germline", "Somatic"]

for i in range(1):
    npz = np.load(f"shap_batch0_subbatch{i}.npz")
    explanation = shap.Explanation(
        # Fold pixels into samples
        npz["values"].reshape((-1, npz["values"].shape[-2], npz["values"].shape[-1])),
        npz["base_values"],
        npz["data"].reshape((-1, npz["data"].shape[-1])),
        feature_names=["read_base", "base_quality", "mapping_quality", "strand", "read_supports_variant", "base_differs_from_ref", "insert_size", "population_allele_frequency"]
    )
    print(f"Batch {i} loaded")
    for j in range(3):
        shap.plots.violin(explanation[..., j], show=False)
        fig = plt.gcf()
        fig.suptitle(f"Explaining prediction of {PREDICTION_TO_STRING[j]}")
        fig.savefig(f"shap_violin_batch{i}.png", dpi=300, bbox_inches="tight")
        plt.close(fig)
