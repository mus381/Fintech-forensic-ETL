import pandas as pd
from datetime import datetime

def test_chaos_patterns_exist():
    """Verify our generator includes realistic chaos patterns"""

    df = pd.read_csv('data/raw/transactions.csv')

    # Test 1: Negative amounts must exist (3-7% range to allow overlap)
    negative_rate = (df['amount'] < 0).mean()
    assert 0.03 <= negative_rate <= 0.10, \
        f"Negative amount rate {negative_rate:.1%} outside 3-10% range"

    # Test 2: NULL user_ids must exist (1-5% range to allow overlap)
    null_rate = df['user_id'].isna().mean()
    assert 0.01 <= null_rate <= 0.05, \
        f"NULL user_id rate {null_rate:.1%} outside 1-5% range"

    # Test 3: Future dates must exist (1-5% range to allow overlap)
    df['created_at'] = pd.to_datetime(df['created_at'])
    future_rate = (df['created_at'] > datetime.now()).mean()
    assert 0.01 <= future_rate <= 0.05, \
        f"Future date rate {future_rate:.1%} outside 1-5% range"

    # Test 4: Duplicates must exist (verify by checking if any transaction_id appears >1 time)
    duplicate_count = df['transaction_id'].duplicated().sum()
    assert duplicate_count >= 1, \
        f"Expected duplicates, found {duplicate_count}"

    print("✓ All chaos patterns validated")
    print(f"  Negative amounts: {negative_rate:.1%}")
    print(f"  NULL user_ids: {null_rate:.1%}")
    print(f"  Future dates: {future_rate:.1%}")
    print(f"  Duplicates: {duplicate_count}")

if __name__ == "__main__":
    test_chaos_patterns_exist()
