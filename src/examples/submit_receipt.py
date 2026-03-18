#!/usr/bin/env python3
"""
Example script to submit a transaction on NEAR testnet with sample actions.

This script demonstrates how to use the ReceiptClient to submit a simple transaction
to the NEAR testnet, including a transfer action, and prints the resulting transaction hash.
"""

import asyncio
import os
from near_api_py import KeyPair
from near_receipt.client import ReceiptClient
from near_receipt.receipt import ReceiptManager

# Configuration
TESTNET_RPC_URL = "https://rpc.testnet.near.org"
SIGNER_ID = os.getenv("NEAR_SIGNER_ID", "your-account.testnet")
PRIVATE_KEY = os.getenv("NEAR_PRIVATE_KEY", "ed25519:...")
RECEIVER_ID = "receiver.testnet"

# Sample action: Transfer 1 NEAR token
ACTIONS = [
    {
        "type": "Transfer",
        "transfer": {
            "deposit": 1_000_000_000_000_000_000_000_000  # 1 NEAR in yoctoNEAR
        }
    }
]

async def main():
    """Submit a transaction on NEAR testnet and print the tx_hash."""
    # Initialize the ReceiptClient with testnet RPC and metadata
    client = ReceiptClient(url=TESTNET_RPC_URL, metadata_path=".near_receipts_testnet.json")
    receipt_manager = ReceiptManager(client)

    try:
        print(f"Submitting transaction from {SIGNER_ID} to {RECEIVER_ID}...")
        transaction = await receipt_manager.submit_transaction(
            signer_id=SIGNER_ID,
            receiver_id=RECEIVER_ID,
            actions=ACTIONS,
            private_key=PRIVATE_KEY,
            finality="final"
        )

        if transaction:
            print(f"✅ Transaction successful!")
            print(f"Tx Hash: {transaction.transaction_hash}")
            print(f"Status: {transaction.status}")
            print(f"Block Height: {transaction.block_height}")
            print(f"Created At: {transaction.created_at}")
        else:
            print("❌ Failed to submit transaction.")
            return

    except Exception as e:
        print(f"❌ Error: {e}")
        return

if __name__ == "__main__":
    asyncio.run(main())
