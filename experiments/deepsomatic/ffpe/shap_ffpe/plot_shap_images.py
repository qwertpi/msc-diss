import matplotlib.pyplot as plt
import numpy as np
import pysam
import shap

FEATURE_NAMES = ["read_base", "base_quality", "mapping_quality", "strand", "read_supports_variant", "base_differs_from_ref", "insert_size", "population_allele_frequency"]
GROUNDTRUTH_VCF = "/home/s2889856/diss-code/data/groundtruth_vcfs/seqc2/high-confidence_sINDEL_sSNV_in_HC_regions_v1.2.1.merged.vcf.gz"
vcf = pysam.VariantFile(GROUNDTRUTH_VCF)

def is_in_vcf(vc):
    # Iterate through all entries in VCF that occur at *any* position *inside* this range
    for match in vcf.fetch(contig=vc[0], start=vc[1], end=vc[2]):
        if match.start == vc[1] and match.end == vc[2] and any((alt in match.alts for alt in vc[3])):
            return "Truth: Somatic"
    return "Truth: No Variant / Germline"

for i in range(3):
    npz = np.load(f"shap_batch0_subbatch{i}.npz", allow_pickle=True)
    explanation = shap.Explanation(
        npz["values"],
        npz["base_values"],
        npz["data"],
    )
    predicted_labels = [["Predicted: No Variant", "Predicted: Germline", "Predicted: Somatic"][p] for p in npz["predictions"]]
    true_labels = [is_in_vcf(vc) for vc in npz["variant_info"]]
    print(f"Batch {i} loaded")
    # jth feature channel
    for j in range(8):
        shap.plots.image(explanation[..., j:j+1], labels=predicted_labels, true_labels=true_labels, show=False)
        fig = plt.gcf()
        fig.suptitle(FEATURE_NAMES[j])
        fig.savefig(f"shap_batch{i}_feat{j}.png", dpi=300, bbox_inches="tight")
        plt.close(fig)
vcf.close()
