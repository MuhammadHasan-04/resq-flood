# Independent check (gfm): runs/M3d/best_model.json

20 Nov 2026 06:29

References: Copernicus Global Flood Monitoring maps of the same Sentinel-1 pass. DLR and LIST are algorithms independent of TU Wien (our label source). 'DLR+LIST agree' counts only pixels where both agree.
Pixels counted: valid in all maps, not permanent water (JRC), not GFM reference water, not GFM exclusion.

| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |
|---|---|---|---|---|---|---|
| all 75 test chips | model vs DLR | 0.762 | 0.703 to 0.813 | 0.771 | 0.985 | 75 |
| all 75 test chips | model vs LIST | 0.771 | 0.716 to 0.815 | 0.779 | 0.987 | 75 |
| all 75 test chips | model vs DLR+LIST agree | 0.836 | 0.789 to 0.871 | 0.840 | 0.993 | 75 |
| all 75 test chips | model vs GFM ensemble | 0.821 | 0.783 to 0.852 | 0.828 | 0.990 | 75 |
| all 75 test chips | model vs GFM TUW | 0.857 | 0.831 to 0.878 | 0.877 | 0.975 | 75 |
| all 75 test chips | TU Wien label vs DLR | 0.746 | 0.682 to 0.800 | 0.754 | 0.987 | 75 |
| all 75 test chips | TU Wien label vs LIST | 0.754 | 0.697 to 0.801 | 0.761 | 0.988 | 75 |
| all 75 test chips | TU Wien label vs DLR+LIST agree | 0.812 | 0.757 to 0.855 | 0.818 | 0.992 | 75 |
| all 75 test chips | DLR vs LIST | 0.770 | 0.708 to 0.821 | 0.874 | 0.866 | 75 |
| Dadu district (36) | model vs DLR | 0.825 | 0.750 to 0.881 | 0.832 | 0.990 | 36 |
| Dadu district (36) | model vs LIST | 0.804 | 0.718 to 0.871 | 0.811 | 0.990 | 36 |
| Dadu district (36) | model vs DLR+LIST agree | 0.884 | 0.834 to 0.920 | 0.888 | 0.995 | 36 |
| Dadu district (36) | model vs GFM ensemble | 0.869 | 0.826 to 0.902 | 0.875 | 0.992 | 36 |
| Dadu district (36) | model vs GFM TUW | 0.893 | 0.864 to 0.916 | 0.906 | 0.984 | 36 |
| Dadu district (36) | TU Wien label vs DLR | 0.820 | 0.743 to 0.877 | 0.825 | 0.992 | 36 |
| Dadu district (36) | TU Wien label vs LIST | 0.799 | 0.710 to 0.868 | 0.804 | 0.992 | 36 |
| Dadu district (36) | TU Wien label vs DLR+LIST agree | 0.877 | 0.818 to 0.916 | 0.880 | 0.995 | 36 |
| Dadu district (36) | DLR vs LIST | 0.803 | 0.712 to 0.876 | 0.879 | 0.903 | 36 |