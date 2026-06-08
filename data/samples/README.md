# Sample Data

## CGC_Causal.xlsx
Variable definitions for a Cracked Gas Compressor (CGC) unit from an ethane cracker plant.
Contains 9 variables: 2 MV, 4 FF, 1 CV_FB, 2 CV_LIM, plus Total_Power.

## CGC_Historian.xlsx
NOT included in this repository (contains real plant data).
To test the system, use your own historian data with the same tag names as CGC_Causal.xlsx.

## Creating Your Own Sample Data

```python
import pandas as pd
import numpy as np

# Create synthetic historian data matching CGC tags
dates = pd.date_range('2024-01-01', periods=1000, freq='1min')
df = pd.DataFrame({
    'Timestamp': dates,
    'CGC_Suction_Pressure': 80 + np.random.randn(1000)*5,
    '4TH_STG_SUCT_PRESS_CNTL': 915 + np.random.randn(1000)*20,
    'K1302_5TH_STG_DISCH_PRES': 3735 + np.random.randn(1000)*50,
    # ... add all your tags
})
df.to_excel('data/samples/CGC_Historian.xlsx', index=False)
```
