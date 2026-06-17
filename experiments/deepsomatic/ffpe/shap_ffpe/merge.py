from abc import ABC, abstractmethod

import numpy as np

SHAP_BATCH_SIZE = 64


class AbstractVariant(ABC):
    reference: str
    alternate: str

    @abstractmethod
    def __init__(self, reference, alternate):
        pass

    @abstractmethod
    def __str__(self):
        pass

    def __hash__(self):
        return hash(str(self))

    def __eq__(self, other):
        return isinstance(other, AbstractVariant) and str(self) == str(other)

    def __ne__(self, other):
        return not (self == other)


class Indel(AbstractVariant):
    def __init__(self, reference, alternate):
        if len(reference) == len(alternate) == 1:
            raise ValueError("Indel constructor called for SNV")
        self.reference = reference
        self.alternate = alternate

    def __str__(self):
        return "Indel"


class SNV(AbstractVariant):
    def __init__(self, reference, alternate):
        if len(reference) != 1 or len(alternate) != 1:
            raise ValueError("SNV constructor called for indel")
        self.reference = reference
        self.alternate = alternate

    def __str__(self):
        return f"SNV_{self.reference}>{self.alternate}"


def parse_variant(variant_string):
    reference, alternate = variant_string.split("/")
    if len(reference) == len(alternate) == 1:
        return SNV(reference, alternate)
    else:
        return Indel(reference, alternate)


class AbstractSHAPData(ABC):
    name: str

    def __str__(self):
        return self.name

    @abstractmethod
    def add_entry(
        self,
        value,
        data,
        base_value,
        true_label,
        predicted_label,
        predicted_variant,
        variant_start,
        variant_end,
    ):
        pass

    @abstractmethod
    def save(self):
        pass


class SHAPDataOuter(AbstractSHAPData):
    def __init__(self, name):
        self.name = name
        self.inner_data = {}

    def add_entry(
        self,
        value,
        data,
        base_value,
        true_label,
        predicted_label,
        predicted_variant,
        variant_start,
        variant_end,
    ):
        variant = parse_variant(predicted_variant)
        if variant not in self.inner_data:
            self.inner_data[variant] = SHAPDataInner(f"{self}_{variant}")
        self.inner_data[variant].add_entry(
            value,
            data,
            base_value,
            true_label,
            predicted_label,
            predicted_variant,
            variant_start,
            variant_end,
        )

    def save(self):
        for inner in self.inner_data.values():
            inner.save()


class SHAPDataInner(AbstractSHAPData):
    def __init__(self, name):
        self.name = name
        self.num_examples = 0
        self.batches = 0
        self.reset()

    def reset(self):
        self.num_examples_cur_batch = 0
        self.values = []
        self.data = []
        self.base_values = []
        self.true_labels = []
        self.predicted_labels = []
        self.predicted_variants = []
        self.variant_starts = []
        self.variant_ends = []

    def add_entry(
        self,
        value,
        data,
        base_value,
        true_label,
        predicted_label,
        predicted_variant,
        variant_start,
        variant_end,
    ):
        self.values.append(value)
        self.data.append(data)
        self.base_values.append(base_value)
        self.true_labels.append(true_label)
        self.predicted_labels.append(predicted_label)
        self.predicted_variants.append(predicted_variant)
        self.variant_starts.append(variant_start)
        self.variant_ends.append(variant_end)
        self.num_examples += 1
        self.num_examples_cur_batch += 1

        if self.num_examples_cur_batch >= SHAP_BATCH_SIZE:
            self.save()

    def save(self):
        print(f"Saving {self} batch {self.batches}")
        # np.savez_compressed(
        #     f"shap_merged_{self}_batch{self.batches}.npz",
        #     values=self.values,
        #     data=self.data,
        #     base_values=self.base_values,
        #     predicted_labels=self.predicted_labels,
        #     predicted_variants=self.predicted_variants,
        #     true_labels=self.true_labels,
        #     variant_starts=self.variant_starts,
        #     variant_ends=self.variant_ends,
        # )
        self.batches += 1
        self.reset()


num_examples = 0
true_positives = SHAPDataOuter("true_positives")
false_positives = SHAPDataOuter("false_positives")
false_negatives = SHAPDataOuter("false_negatives")
i = 0
while True:
    j = 0
    while True:
        try:
            npz = np.load(f"shap_batch{i}_subbatch{j}.npz")
            num_examples += npz["values"].shape[0]
            for (
                value,
                data,
                true_label,
                predicted_label,
                predicted_variant,
                variant_start,
                variant_end,
            ) in zip(
                npz["values"],
                npz["data"],
                npz["true_labels"],
                npz["predicted_labels"],
                npz["predicted_variants"],
                npz["variant_starts"],
                npz["variant_ends"],
                strict=True,
            ):
                if true_label == True and predicted_label == 2:
                    true_positives.add_entry(
                        value,
                        data,
                        npz["base_values"],
                        true_label,
                        predicted_label,
                        predicted_variant,
                        variant_start,
                        variant_end,
                    )
                elif true_label == False and predicted_label == 2:
                    false_positives.add_entry(
                        value,
                        data,
                        npz["base_values"],
                        true_label,
                        predicted_label,
                        predicted_variant,
                        variant_start,
                        variant_end,
                    )
                elif true_label == True and predicted_label != 2:
                    false_negatives.add_entry(
                        value,
                        data,
                        npz["base_values"],
                        true_label,
                        predicted_label,
                        predicted_variant,
                        variant_start,
                        variant_end,
                    )
                else:
                    raise ValueError(
                        "There should have been no true negatives with explanations"
                    )

            j += 1
        except FileNotFoundError:
            break
    if j == 0:
        break
    i += 1

true_positives.save()
false_positives.save()
false_negatives.save()

true_positives_counts = {}
false_positives_counts = {}
false_negatives_counts = {}

print(f"Done merging {num_examples} examples")

for inner_data in true_positives.inner_data.values():
    true_positives_counts[str(inner_data).split("true_positives_")[1]] = inner_data.num_examples

for inner_data in false_positives.inner_data.values():
    false_positives_counts[str(inner_data).split("false_positives_")[1]] = inner_data.num_examples

for inner_data in false_negatives.inner_data.values():
    false_negatives_counts[str(inner_data).split("false_negatives_")[1]] = inner_data.num_examples

for k, tp in true_positives_counts.items():
    p = tp / (tp + false_positives_counts[k])
    print(f"Precision: {k}: {p}")
    r = tp / (tp + false_negatives_counts[k])
    print(f"Recall: {k}: {r}")
    f1 = 2 * tp / (2 * tp + false_positives_counts[k] + false_negatives_counts[k])
    print(f"F1: {k}: {f1}")
# for outer_data in (true_positives, false_positives, false_negatives):
#     for inner_data in outer_data.inner_data.values():
#         print(f"{inner_data.num_examples} in {inner_data}")

