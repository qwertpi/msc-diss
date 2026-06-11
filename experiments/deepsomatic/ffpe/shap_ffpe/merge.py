import numpy as np

SHAP_BATCH_SIZE = 64

num_examples = 0
num_examples_cur_batch = 0
batches = 0
values = []
data = []
true_labels = []
predicted_labels = []
predicted_variants = []

i = 0
while True:
    j = 0
    while True:
        try:
            npz = np.load(f"shap_batch{i}_subbatch{j}.npz")
            num_examples_cur_batch += npz["values"].shape[0]
            num_examples += npz["values"].shape[0]
            values.append(npz["values"])
            data.append(npz["data"])
            true_labels.append(npz["true_labels"])
            predicted_labels.append(npz["predicted_labels"])
            predicted_variants.append(npz["predicted_variants"])

            if num_examples_cur_batch >= SHAP_BATCH_SIZE:
                np.savez_compressed(
                f"shap_merged_batch{batches}.npz",
                values=np.concatenate(values),
                data=np.concatenate(data),
                predicted_labels=np.concatenate(predicted_labels),
                predicted_variants=np.concatenate(predicted_variants),
                true_labels=np.concatenate(true_labels),
                )
                batches += 1
                num_examples_cur_batch = 0
                values = []
                data = []
                true_labels = []
                predicted_labels = []
                predicted_variants = []

            print(f"{num_examples} processed in total")
            j += 1
        except FileNotFoundError:
            break
    if j == 0:
        break
    i += 1

np.savez_compressed(
f"shap_merged_batch{batches}.npz",
values=np.concatenate(values),
data=np.concatenate(data),
predicted_labels=np.concatenate(predicted_labels),
predicted_variants=np.concatenate(predicted_variants),
true_labels=np.concatenate(true_labels),
)