import random
import csv
from datetime import datetime, timedelta

BASE_TIMESTAMP = datetime(2024, 1, 1, 12, 0, 0)

# Deterministic randomness
random.seed(42)

# Generate 100 fake transactions
transactions = []
for i in range(100):
    base_time = BASE_TIMESTAMP  # fixed starting point
    created_at = base_time + timedelta(days=random.randint(0, 30))

    transaction = {
        'transaction_id': i + 1,
        'user_id': random.randint(1, 50),
        'amount': round(random.uniform(10, 1000), 2),
        'currency': random.choice(['USD', 'EUR', 'GBP']),
        'status': random.choice(['completed', 'pending', 'failed']),
        'created_at': created_at
    }
    transactions.append(transaction)


# After the for loop that creates 100 transactions, add this:

# CHAOS PATTERN 1: Negative amounts (5% of transactions)
# Why: Refunds, chargebacks, accounting corrections
num_negative = int(len(transactions) * 0.05)
for i in range(num_negative):
    transactions[i]['amount'] = -abs(transactions[i]['amount'])

# CHAOS PATTERN 2: Future dates (2% of transactions)
# Why: Timezone bugs, system clock drift, scheduled payments
num_future = int(len(transactions) * 0.02)
future_date = datetime(2025, 12, 31, 23, 59, 59)
for i in range(100, 100 + num_future):  # Start after first 100
    transactions[i % len(transactions)]['created_at'] = future_date

# CHAOS PATTERN 3: NULL user_id (1% of transactions)
# Why: Anonymous checkout, guest users, data pipeline failures
num_null = int(len(transactions) * 0.01)
for i in range(num_null):
    transactions[i]['user_id'] = None

# CHAOS PATTERN 4: Duplicate transactions (3% of transactions)
# Why: User double-clicks submit button, network retries
num_duplicates = int(len(transactions) * 0.03)
duplicates = [transactions[i].copy() for i in range(num_duplicates)]
transactions.extend(duplicates)

print(f"Generated {len(transactions)} transactions (includes {num_duplicates} duplicates)")


# BEFORE writing CSV, add this inspection block:
print("\n=== DATA QUALITY INSPECTION ===")
print(f"Total rows: {len(transactions)}")
print(f"Negative amounts: {sum(1 for t in transactions if t['amount'] < 0)}")
print(f"NULL user_ids: {sum(1 for t in transactions if t['user_id'] is None)}")
print(f"Future dates: {sum(1 for t in transactions if t['created_at'] > datetime.now())}")

# --- Sample Negative Amount ---
negatives = [t for t in transactions if t['amount'] < 0]
if len(negatives) >= 3:
    print(negatives[:3])
elif negatives:
    print(negatives)
else:
    print("No negative amount transactions found")


# --- Sample NULL user_id ---
null_users = [t for t in transactions if t['user_id'] is None]
if len(null_users) >= 3:
    print(null_users[:3])
elif null_users:
    print(null_users)
else:
    print("No NULL user_id transactions found")


# --- Sample Future Date ---
future_dates = [t for t in transactions if t['created_at'] > datetime.now()]
if len(future_dates) >= 3:
    print(future_dates[:3])
elif future_dates:
    print(future_dates)
else:
    print("No future-dated transactions found")




# Save to CSV
with open('data/raw/transactions.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['transaction_id', 'user_id', 'amount', 'currency', 'status', 'created_at'])
    writer.writeheader()
    writer.writerows(transactions)

print(f"Generated {len(transactions)} transactions")
