import pandas as pd
import pytest

from br_debt.data import load_sample


@pytest.fixture(scope="session")
def panel() -> pd.DataFrame:
    """Committed sample of the monthly panel (2015-01 to 2024-12), no network needed."""
    return load_sample()
