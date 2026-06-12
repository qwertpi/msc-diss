import numpy as np

SHAP_BATCH_SIZE = 64

class SHAPData:
    def __init__(self, name):
        self.name = name
        self.num_examples = 0
        self.batches = 0
        self.reset()

    def reset(self):
        self.num_examples_cur_batch = 0
        self.values = []
        self.data = []
        self.true_labels = []
        self.predicted_labels = []
        self.predicted_variants = []

    def add_entry(self, value, data, true_label, predicted_label, predicted_variant):
        self.values.append(value)
        self.data.append(data)
        self.true_labels.append(true_label)
        self.predicted_labels.append(predicted_label)
        self.predicted_variants.append(predicted_variant)
        self.num_examples += 1
        self.num_examples_cur_batch += 1

        if self.num_examples_cur_batch >= SHAP_BATCH_SIZE:
            self.save()

    def save(self):
        print(f"Saving {self.name} batch {self.batches}")
        np.savez_compressed(
            f"shap_merged_{self.name}_batch{self.batches}.npz",
            values=self.values,
            data=self.data,
            predicted_labels=self.predicted_labels,
            predicted_variants=self.predicted_variants,
            true_labels=self.true_labels,
        )
        self.batches += 1
        self.reset()


num_examples = 0
true_positives = SHAPData("true_positives")
false_positives = SHAPData("false_positives")
false_negatives = SHAPData("false_negatives")
i = 0
while True:
    j = 0
    while True:
        try:
            npz = np.load(f"shap_batch{i}_subbatch{j}.npz")
            num_examples += npz["values"].shape[0]
            for value, data, true_label, predicted_label, predicted_variant in zip(npz["values"], npz["data"], npz["true_labels"],npz["predicted_labels"],npz["predicted_variants"], strict=True):
                if true_label == True and predicted_label == 2:
                    true_positives.add_entry(value, data, true_label, predicted_label, predicted_variant)
                elif true_label == False and predicted_label == 2:
                    false_positives.add_entry(value, data, true_label, predicted_label, predicted_variant)
                elif true_label == True and predicted_label != 2:
                    false_negatives.add_entry(value, data, true_label, predicted_label, predicted_variant)
                else:
                    raise ValueError("There should have been no true negatives with explanations")

            j += 1
        except FileNotFoundError:
            break
    if j == 0:
        break
    i += 1

true_positives.save()
false_positives.save()
false_negatives.save()

print(f"Done merging {num_examples} examples")
print(f"{true_positives.num_examples} true positives")
print(f"{false_positives.num_examples} false positives")
print(f"{false_negatives.num_examples} false negatives")
