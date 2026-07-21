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


def plot(data_paths, output_name, title_name):
    print(f"Plotting {title_name}")
    values = []
    data = []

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
            f"plots/shap_violin_{output_name}_output{j}.png", dpi=300, bbox_inches="tight"
        )
        plt.close(fig)
    print("Plotted")


# Set comprehension for de-duplication
cohorts = {
    p.name.split("_batch", maxsplit=1)[0].split("shap_merged_", maxsplit=1)[1]
    for p in Path.cwd().glob("shap_out/shap_merged_*.npz")
}

for cohort in cohorts:
    plot(
        Path.cwd().glob(f"shap_out/shap_merged_{cohort}_batch*.npz"),
        cohort,
        cohort.replace("_", " ").title().replace("Snv", "SNV"),
    )

print("Done")
