import matplotlib.pyplot as plt
import numpy as np
import shap

PREDICTION_TO_STRING = ["No Variant", "Germline", "Somatic"]
FEATURE_NAMES = ["read_base", "base_quality", "mapping_quality", "strand", "read_supports_variant", "base_differs_from_ref", "insert_size", "population_allele_frequency"]


def plot(data_path, output_name, title_name):
    print(f"Plotting {title_name}")
    npz = np.load(data_path)
    explanation = shap.Explanation(
        # Fold pixels into samples
        values=npz["values"].reshape((-1, npz["values"].shape[-2], npz["values"].shape[-1])),
        data=npz["data"].reshape((-1, npz["data"].shape[-1])),
        feature_names=FEATURE_NAMES
    )
    for j in range(3):
        shap.plots.violin(explanation[..., j], show=False)
        fig = plt.gcf()
        fig.suptitle(f"Explaining prediction of {PREDICTION_TO_STRING[j]} in {title_name}")
        fig.savefig(f"shap_violin_{output_name}_output{j}.png", dpi=300, bbox_inches="tight")
        plt.close(fig)
    print("Plotted")

plot("shap_merged_true_positives_batch0.npz", "true_positives", "True Positives")
plot("shap_merged_false_positives_batch0.npz", "false_positives", "False Positives")
plot("shap_merged_false_negatives_batch0.npz", "false_negatives", "False Negatives")
print("Done")
