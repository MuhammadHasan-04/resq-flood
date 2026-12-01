# Evaluation  (threshold 0.4, TTA True, channels lee)

| Split | Chips | U-Net water IoU | F1 | Precision | Recall | Pixel accuracy | U-Net flood IoU | Fused (confirmed) IoU / precision | Chip flood yes/no accuracy | VV threshold IoU | Otsu IoU |
|---|---|---|---|---|---|---|---|---|---|---|---|
| val | 71 | 0.765 | 0.867 | 0.856 | 0.879 | 0.972 | 0.761 | 0.726 / 0.892 | 0.930 | 0.708 | 0.354 |
| test | 75 | 0.898 | 0.946 | 0.929 | 0.964 | 0.955 | 0.897 | 0.873 / 0.962 | 0.973 | 0.870 | 0.794 |
| test_dadu_district | 36 | 0.921 | 0.959 | 0.937 | 0.982 | 0.960 | 0.920 | 0.910 / 0.969 | 0.972 | 0.906 | 0.802 |
| test_external_s1f_hand | 28 | 0.205 | 0.340 | 0.253 | 0.520 | 0.849 | 0.150 | 0.222 / 0.283 | 0.429 | 0.208 | 0.115 |
