# Independent check (gfm): runs/M3a/best_model.json

20 Nov 2026 04:09

References: Copernicus Global Flood Monitoring maps of the same Sentinel-1 pass. DLR and LIST are algorithms independent of TU Wien (our label source). 'DLR+LIST agree' counts only pixels where both agree.
Pixels counted: valid in all maps, not permanent water (JRC), not GFM reference water, not GFM exclusion.

| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |
|---|---|---|---|---|---|---|
| all 75 test chips | model vs DLR | 0.763 | 0.703 to 0.814 | 0.773 | 0.982 | 75 |
| all 75 test chips | model vs LIST | 0.772 | 0.718 to 0.816 | 0.782 | 0.985 | 75 |
| all 75 test chips | model vs DLR+LIST agree | 0.837 | 0.790 to 0.873 | 0.843 | 0.992 | 75 |
| all 75 test chips | model vs GFM ensemble | 0.822 | 0.784 to 0.853 | 0.831 | 0.988 | 75 |
| all 75 test chips | model vs GFM TUW | 0.858 | 0.833 to 0.879 | 0.880 | 0.973 | 75 |
| all 75 test chips | TU Wien label vs DLR | 0.746 | 0.682 to 0.800 | 0.754 | 0.987 | 75 |
| all 75 test chips | TU Wien label vs LIST | 0.754 | 0.697 to 0.801 | 0.761 | 0.988 | 75 |
| all 75 test chips | TU Wien label vs DLR+LIST agree | 0.812 | 0.757 to 0.855 | 0.818 | 0.992 | 75 |
| all 75 test chips | DLR vs LIST | 0.770 | 0.708 to 0.821 | 0.874 | 0.866 | 75 |
| Dadu district (36) | model vs DLR | 0.825 | 0.750 to 0.881 | 0.835 | 0.987 | 36 |
| Dadu district (36) | model vs LIST | 0.806 | 0.720 to 0.872 | 0.814 | 0.988 | 36 |
| Dadu district (36) | model vs DLR+LIST agree | 0.886 | 0.834 to 0.921 | 0.892 | 0.993 | 36 |
| Dadu district (36) | model vs GFM ensemble | 0.870 | 0.826 to 0.903 | 0.878 | 0.990 | 36 |
| Dadu district (36) | model vs GFM TUW | 0.893 | 0.865 to 0.916 | 0.909 | 0.981 | 36 |
| Dadu district (36) | TU Wien label vs DLR | 0.820 | 0.743 to 0.877 | 0.825 | 0.992 | 36 |
| Dadu district (36) | TU Wien label vs LIST | 0.799 | 0.710 to 0.868 | 0.804 | 0.992 | 36 |
| Dadu district (36) | TU Wien label vs DLR+LIST agree | 0.877 | 0.818 to 0.916 | 0.880 | 0.995 | 36 |
| Dadu district (36) | DLR vs LIST | 0.803 | 0.712 to 0.876 | 0.879 | 0.903 | 36 |