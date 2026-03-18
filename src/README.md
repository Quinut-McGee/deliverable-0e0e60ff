# near-receipt-py

[![PyPI](https://img.shields.io/pypi/v/near-receipt-py)](https://pypi.org/project/near-receipt-py/)
[![PyPI - Python Version](https://img.shields.io/pypi/pyversions/near-receipt-py)](https://pypi.org/project/near-receipt-py/)
[![License](https://img.shields.io/pypi/l/near-receipt-py)](https://pypi.org/project/near-receipt-py/)
[![CI](https://github.com/yourusername/near-receipt-py/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/near-receipt-py/actions/workflows/ci.yml)
[![PyPI Downloads](https://img.shields.io/pypi/dw/near-receipt-py)](https://pypistats.org/packages/near-receipt-py)

A Python package for managing receipts on the NEAR blockchain with full CRUD operations, type safety, and local metadata persistence.

## Installation

Install via pip:

```bash
pip install near-receipt-py
```

Or install from source:

```bash
git clone https://github.com/yourusername/near-receipt-py.git
cd near-receipt-py
pip install .
```

## Basic Usage

```python
from near_receipt.client import ReceiptClient
from near_receipt.receipt import ReceiptManager
from near_api_py import KeyPair

# Initialize client
client = ReceiptClient(url="https://rpc.mainnet.near.org", metadata_path=".near_receipts.json")
receipt_manager = ReceiptManager(client)

# Submit a transaction
actions = [
    {
        "type": "Transfer",
        "transfer": {
            "deposit": 1_000_000_000_000_000_000_000_000  # 1 NEAR in yoctoNEAR
        }
    }
]

transaction = await receipt_manager.submit_transaction(
    signer_id="your-account.testnet",
    receiver_id="receiver.testnet",
    actions=actions,
    private_key="ed25519:...",
    finality="final"
)

if transaction:
    print(f"Transaction successful: {transaction.transaction_hash}")
```

## Examples

### 1. Submit a Transaction

```python
# examples/submit_receipt.py
import asyncio
import os
from near_receipt.receipt import ReceiptManager

TESTNET_RPC_URL = "https://rpc.testnet.near.org"
SIGNER_ID = os.getenv("NEAR_SIGNER_ID", "your-account.testnet")
PRIVATE_KEY = os.getenv("NEAR_PRIVATE_KEY", "ed25519:...")
RECEIVER_ID = "receiver.testnet"

ACTIONS = [
    {
        "type": "Transfer",
        "transfer": {
            "deposit": 1_000_000_000_000_000_000_000_000
        }
    }
]

async def main():
    client = ReceiptClient(url=TESTNET_RPC_URL, metadata_path=".near_receipts_testnet.json")
    receipt_manager = ReceiptManager(client)

    transaction = await receipt_manager.submit_transaction(
        signer_id=SIGNER_ID,
        receiver_id=RECEIVER_ID,
        actions=ACTIONS,
        private_key=PRIVATE_KEY,
        finality="final"
    )

    if transaction:
        print(f"✅ Tx Hash: {transaction.transaction_hash}")
        print(f"Status: {transaction.status}")

asyncio.run(main())
```

### 2. Fetch a Receipt by ID

```python
# examples/get_receipt.py
import asyncio
import os
from near_receipt.receipt import ReceiptManager

MAINNET_RPC_URL = "https://rpc.mainnet.near.org"
RECEIPT_ID = os.getenv("NEAR_RECEIPT_ID", "9Lq5jZ9v8L1QZvW3kG2c1HvR2p6u9oX3vK6r6sDz9w6u")

async def main():
    client = ReceiptClient(url=MAINNET_RPC_URL, metadata_path=".near_receipts_mainnet.json")
    receipt_manager = ReceiptManager(client)

    receipt = await receipt_manager.get_receipt(receipt_id=RECEIPT_ID)

    if receipt:
        print(f"Receipt ID: {receipt.receipt_id}")
        print(f"Status: {receipt.status}")
        print(f"Created At: {receipt.created_at}")
    else:
        print("Receipt not found.")

asyncio.run(main())
```

### 3. List Recent Receipts

```python
# examples/list_receipts.py
import asyncio
import os
from near_receipt.receipt import ReceiptManager

TESTNET_RPC_URL = "https://rpc.testnet.near.org"
ACCOUNT_ID = os.getenv("NEAR_ACCOUNT_ID", "testnet")

async def list_recent_receipts(account_id: str, rpc_url: str = TESTNET_RPC_URL, max_receipts: int = 100):
    client = ReceiptClient(url=rpc_url, metadata_path=".near_receipts_testnet.json")
    receipt_manager = ReceiptManager(client)

    response = await client._http_client.post(
        rpc_url,
        json={
            "jsonrpc": "2.0",
            "id": "1",
            "method": "view_receipts",
            "params": {"account_id": account_id, "limit": max_receipts}
        }
    )
    response.raise_for_status()
    data = response.json()

    if "result" in data and "receipts" in data["result"]:
        receipts = data["result"]["receipts"]
        print(f"Found {len(receipts)} receipt(s):")
        for r in receipts:
            print(f"  - {r.get('receipt_id', 'N/A')}: {r.get('status', 'unknown')}")
    else:
        print("No receipts found.")

async def main():
    await list_recent_receipts(account_id=ACCOUNT_ID)

asyncio.run(main())
```

## Features

- ✅ **CRUD Operations**: Create, read, update, and delete receipt operations
- ✅ **Type Safety**: Pydantic models with validation for receipt and transaction data
- ✅ **Local Metadata**: Persistent storage of archived receipt IDs
- ✅ **Async Support**: Full async I/O using `httpx` and `asyncio`
- ✅ **Error Handling**: Comprehensive exception handling with meaningful messages
- ✅ **Environment Variables**: Secure configuration via `.env` files

## Requirements

- Python 3.8+
- `near-api-py>=1.0.0`
- `pydantic>=1.8.0`
- `httpx>=0.23.0`

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## License

MIT License – see [LICENSE](LICENSE) for details.
