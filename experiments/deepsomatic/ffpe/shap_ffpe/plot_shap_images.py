import matplotlib.pyplot as plt
import numpy as np
import shap

PREDICTION_TO_STRING = ["No Variant", "Germline", "Somatic"]
FEATURE_NAMES = ["read_base", "base_quality", "mapping_quality", "strand", "read_supports_variant", "base_differs_from_ref", "insert_size", "population_allele_frequency"]

for i in range(1):
    npz = np.load(f"shap_merged_batch{i}.npz")
    explanation = shap.Explanation(
        values=npz["values"],
        data=npz["data"],
    )
    predicted_labels = [["Predicted: No Variant", f"Predicted: Germline ({variant})", f"Predicted: Somatic ({variant})"][pl] for pl, variant in zip(npz["predicted_labels"], npz["predicted_variants"], strict=True)]
    true_labels = [["Truth: No Variant / Germline", f"Truth: Somatic ({variant})"][int(tl)] for tl, variant in zip(npz["true_labels"], npz["predicted_variants"], strict=True)]
    print(f"Batch {i} loaded")

    # jth feature channel
    for j in range(8):
        # kth output neuron
        for k in range(3):
            shap.plots.image(explanation[-5:-1, ..., j:j+1, k], labels=predicted_labels[-5:-1], true_labels=true_labels[-5:-1], show=False)
            fig = plt.gcf()
            fig.suptitle(f"{FEATURE_NAMES[j]}; explaining prediction of {PREDICTION_TO_STRING[k]}")
            fig.savefig(f"shap_image_batch{i}_feat{j}_output{k}.png", dpi=300, bbox_inches="tight")
            plt.close(fig)
print("Done")
