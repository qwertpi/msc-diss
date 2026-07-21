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
rng = np.random.default_rng()


def plot(data_path, output_name, title_name):
    print(f"Plotting {title_name}")
    npz = np.load(data_path)
    explanation = shap.Explanation(
        values=npz["values"],
        data=npz["data"],
    )
    idxs = rng.integers(0, len(explanation), size=4)
    explanation = explanation[idxs]
    predicted_labels = [
        [
            "Predicted: No Variant",
            f"Predicted: Germline ({variant})",
            f"Predicted: Somatic ({variant})",
        ][pl]
        for pl, variant in zip(
            npz["predicted_labels"][idxs], npz["predicted_variants"][idxs], strict=True
        )
    ]
    true_labels = [
        ["Truth: No Variant / Germline", f"Truth: Somatic ({variant})"][int(tl)]
        for tl, variant in zip(
            npz["true_labels"][idxs], npz["predicted_variants"][idxs], strict=True
        )
    ]
    # jth feature channel
    for j in range(8):
        # kth output neuron
        for k in range(3):
            shap.plots.image(
                explanation[..., j : j + 1, k],
                labels=predicted_labels,
                true_labels=true_labels,
                show=False,
            )
            fig = plt.gcf()
            fig.suptitle(
                f"{FEATURE_NAMES[j]}; explaining prediction of {PREDICTION_TO_STRING[k]} in {title_name}"
            )
            fig.savefig(
                f"plots/shap_image_{output_name}_feat{j}_output{k}.png",
                dpi=300,
                bbox_inches="tight",
            )
            plt.close(fig)
            print(f"Saved shap_image_{output_name}_feat{j}_output{k}.png")
    print("Plotted")
