"""tests/test_algorithms.py — Unit tests for causal algorithms."""
import pandas as pd
import numpy as np
import pytest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.algorithms.pearson         import run_pearson
from src.algorithms.ccf             import run_ccf
from src.algorithms.granger         import run_granger
from src.algorithms.mutual_info     import run_mutual_info
from src.algorithms.transfer_entropy import run_transfer_entropy

def make_historian(n=200):
    """Create synthetic historian with known causal structure."""
    np.random.seed(42)
    x = np.cumsum(np.random.randn(n)) * 0.5
    y = 0.8 * x + np.random.randn(n) * 0.3   # x causes y
    z = np.random.randn(n)                      # z is independent
    df = pd.DataFrame({"X":x, "Y":y, "Z":z},
                      index=pd.date_range("2024-01-01", periods=n, freq="1min"))
    return df

def test_pearson_finds_causal_link():
    df = make_historian()
    results = run_pearson(df, ["X","Y","Z"], min_corr=0.3)
    pairs = [(r["cause"], r["effect"]) for r in results]
    assert ("X","Y") in pairs, "Pearson should find X→Y"

def test_pearson_no_spurious_link():
    df = make_historian()
    results = run_pearson(df, ["X","Y","Z"], min_corr=0.5)
    pairs = [(r["cause"], r["effect"]) for r in results]
    assert ("X","Z") not in pairs, "Pearson should not find X→Z (independent)"

def test_ccf_finds_lagged_link():
    n = 300
    np.random.seed(0)
    x = np.random.randn(n)
    y = np.zeros(n)
    for i in range(5, n): y[i] = 0.7*x[i-5] + 0.3*np.random.randn()
    df = pd.DataFrame({"X":x,"Y":y}, index=pd.date_range("2024",periods=n,freq="1min"))
    results = run_ccf(df, ["X","Y"])
    found = [r for r in results if r["cause"]=="X" and r["effect"]=="Y"]
    assert len(found) > 0, "CCF should find X→Y with lag"
    assert found[0]["lag"] > 0, "Lag should be positive"

def test_granger_finds_causal_direction():
    n = 300
    np.random.seed(1)
    x = np.random.randn(n)
    y = np.zeros(n)
    for i in range(3, n): y[i] = 0.6*x[i-3] + 0.4*np.random.randn()
    df = pd.DataFrame({"X":x,"Y":y}, index=pd.date_range("2024",periods=n,freq="1min"))
    results_xy = run_granger(df, ["X","Y"])
    results_yx = run_granger(df, ["Y","X"])
    xy_found = any(r["cause"]=="X" and r["effect"]=="Y" for r in results_xy)
    yx_found = any(r["cause"]=="Y" and r["effect"]=="X" for r in results_yx)
    assert xy_found, "Granger should find X→Y"
    assert not yx_found, "Granger should NOT find Y→X"

def test_algorithms_return_valid_structure():
    df = make_historian()
    tags = ["X","Y","Z"]
    for fn in [run_pearson, run_ccf, run_granger, run_mutual_info, run_transfer_entropy]:
        results = fn(df, tags)
        for r in results:
            assert "cause" in r
            assert "effect" in r
            assert "score" in r
            assert 0 <= r["score"], f"Score should be non-negative: {r['score']}"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
