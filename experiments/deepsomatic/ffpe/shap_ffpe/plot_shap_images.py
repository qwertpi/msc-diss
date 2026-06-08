import matplotlib.pyplot as plt
import numpy as np
import shap

FEATURE_NAMES = ["read_base", "base_quality", "mapping_quality", "strand", "read_supports_variant", "base_differs_from_ref", "insert_size", "population_allele_frequency"]

for i in range(3):
    npz = np.load(f"shap_batch0_subbatch{i}.npz")
    explanation = shap.Explanation(
        npz["values"],
        npz["base_values"],
        npz["data"],
    )
    predicted_labels = [["Predicted: No Variant", "Predicted: Germline", "Predicted: Somatic"][pl] for pl in npz["predicted_labels"]]
    true_labels = [["Truth: No Variant / Germline", "Truth: Somatic"][int(tl)] for tl in npz["true_labels"]]
    print(f"Batch {i} loaded")
    # jth feature channel
    for j in range(8):
        shap.plots.image(explanation[..., j:j+1], labels=predicted_labels, true_labels=true_labels, show=False)
        fig = plt.gcf()
        fig.suptitle(FEATURE_NAMES[j])
        fig.savefig(f"shap_batch{i}_feat{j}.png", dpi=300, bbox_inches="tight")
        plt.close(fig)
