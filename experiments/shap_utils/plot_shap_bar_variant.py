from pathlib import Path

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


def plot(cohorts, output_name, title_name):
    print(f"Plotting {title_name}")
    cohorts_explanations = {}

    for cohort_name, data_paths in cohorts.items():
        values = []
        data = []
        base_values = []
        for data_path in data_paths:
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
            data.append(np.sum(flattened_data, axis=1))
            base_values.append(npz["base_values"])

        explanation = shap.Explanation(
            values=np.concatenate(values),
            base_values=np.concatenate(base_values),
            data=np.concatenate(data),
            feature_names=FEATURE_NAMES,
        )
        cohorts_explanations[cohort_name] = explanation
    for j in range(3):
        shap.plots.bar({k: cohorts_explanations[k][..., j] for k in list(sorted(cohorts_explanations.keys()))[:8]}, show=False)
        fig = plt.gcf()
        fig.suptitle(
            f"Explaining prediction of {PREDICTION_TO_STRING[j]} in {title_name}"
        )
        fig.savefig(
            f"plots/shap_bar_{output_name}_output{j}.png", dpi=300, bbox_inches="tight"
        )
        plt.close(fig)
    print("Plotted")


for error_type in ("true_positives", "false_positives", "false_negatives"):
    # Set comprehension for de-duplication
    cohorts_names = {
        p.name.split("_batch", maxsplit=1)[0].split("shap_merged_", maxsplit=1)[1]
        for p in Path.cwd().glob(f"shap_out/shap_merged_{error_type}*.npz")
    }

    cohorts = {name.replace("_", " ").title().replace("Snv", "SNV"): Path.cwd().glob(f"shap_out/shap_merged_{name}_batch*.npz") for name in cohorts_names}
    plot(cohorts, error_type, error_type.replace("_", " ").title())
    print("Done")
