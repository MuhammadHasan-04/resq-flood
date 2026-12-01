# Independent check (gfm): runs/M2/best_model.json

19 Nov 2026 23:28

References: Copernicus Global Flood Monitoring maps of the same Sentinel-1 pass. DLR and LIST are algorithms independent of TU Wien (our label source). 'DLR+LIST agree' counts only pixels where both agree.
Pixels counted: valid in all maps, not permanent water (JRC), not GFM reference water, not GFM exclusion.

| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |
|---|---|---|---|---|---|---|
| all 75 test chips | model vs DLR | 0.734 | 0.670 to 0.788 | 0.738 | 0.993 | 75 |
| all 75 test chips | model vs LIST | 0.741 | 0.683 to 0.788 | 0.745 | 0.994 | 75 |
| all 75 test chips | model vs DLR+LIST agree | 0.795 | 0.741 to 0.839 | 0.797 | 0.997 | 75 |
| all 75 test chips | model vs GFM ensemble | 0.787 | 0.744 to 0.825 | 0.790 | 0.996 | 75 |
| all 75 test chips | model vs GFM TUW | 0.833 | 0.802 to 0.859 | 0.843 | 0.987 | 75 |
| all 75 test chips | TU Wien label vs DLR | 0.746 | 0.682 to 0.800 | 0.754 | 0.987 | 75 |
| all 75 test chips | TU Wien label vs LIST | 0.754 | 0.697 to 0.801 | 0.761 | 0.988 | 75 |
| all 75 test chips | TU Wien label vs DLR+LIST agree | 0.812 | 0.757 to 0.855 | 0.818 | 0.992 | 75 |
| all 75 test chips | DLR vs LIST | 0.770 | 0.708 to 0.821 | 0.874 | 0.866 | 75 |
| Dadu district (36) | model vs DLR | 0.800 | 0.719 to 0.864 | 0.803 | 0.995 | 36 |
| Dadu district (36) | model vs LIST | 0.781 | 0.692 to 0.850 | 0.783 | 0.996 | 36 |
| Dadu district (36) | model vs DLR+LIST agree | 0.852 | 0.786 to 0.898 | 0.854 | 0.998 | 36 |
| Dadu district (36) | model vs GFM ensemble | 0.841 | 0.788 to 0.883 | 0.844 | 0.997 | 36 |
| Dadu district (36) | model vs GFM TUW | 0.872 | 0.834 to 0.902 | 0.877 | 0.993 | 36 |
| Dadu district (36) | TU Wien label vs DLR | 0.820 | 0.743 to 0.877 | 0.825 | 0.992 | 36 |
| Dadu district (36) | TU Wien label vs LIST | 0.799 | 0.710 to 0.868 | 0.804 | 0.992 | 36 |
| Dadu district (36) | TU Wien label vs DLR+LIST agree | 0.877 | 0.818 to 0.916 | 0.880 | 0.995 | 36 |
| Dadu district (36) | DLR vs LIST | 0.803 | 0.712 to 0.876 | 0.879 | 0.903 | 36 |