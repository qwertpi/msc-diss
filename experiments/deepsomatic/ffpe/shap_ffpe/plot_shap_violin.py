from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import shap

PREDICTION_TO_STRING = ["No Variant", "Germline", "Somatic"]
FEATURE_NAMES = [
    "read_base",
    "base_quality",
    "mapping_quality",
    "strand",
    "read_supports_variant",
    "base_differs_from_ref",
    "insert_size",
    "population_allele_frequency",
]


def plot(data_paths, output_name, title_name):
    print(f"Plotting {title_name}")
    values = []
    data = []

    for data_path in data_paths:
        print(f"Loading {type(data_path)} {data_path}")
        npz = np.load(data_path)
        flattened_values = npz["values"].reshape(
            (
                npz["values"].shape[0],
                -1,
                npz["values"].shape[-2],
                npz["values"].shape[-1],
            )
        )
        values.append(np.sum(flattened_values, axis=1))
        flattened_data = npz["data"].reshape(
            (npz["data"].shape[0], -1, npz["data"].shape[-1])
        )
        data.append(
            np.sum(
                flattened_data,
                axis=1,
            )
        )

    explanation = shap.Explanation(
        values=np.concatenate(values),
        data=np.concatenate(data),
        feature_names=FEATURE_NAMES,
    )

    for j in range(3):
        shap.plots.violin(explanation[..., j], show=False)
        fig = plt.gcf()
        fig.suptitle(
            f"Explaining prediction of {PREDICTION_TO_STRING[j]} in {title_name}"
        )
        fig.savefig(
            f"shap_violin_{output_name}_output{j}.png", dpi=300, bbox_inches="tight"
        )
        plt.close(fig)
    print("Plotted")


plot(
    Path.cwd().glob("shap_merged_true_positives_batch*.npz"),
    "true_positives",
    "True Positives",
)
plot(
    Path.cwd().glob("shap_merged_false_positives_batch*.npz"),
    "false_positives",
    "False Positives",
)
plot(
    Path.cwd().glob("shap_merged_false_negatives_batch*.npz"),
    "false_negatives",
    "False Negatives",
)
print("Done")
