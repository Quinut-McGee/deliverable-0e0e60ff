#!/usr/bin/env python3
"""
Example script to fetch a receipt by its ID from the NEAR blockchain.

This script demonstrates how to use the ReceiptClient to retrieve a specific receipt
using its receipt ID. It prints detailed information about the receipt if found,
or handles the case where the receipt does not exist gracefully.
"""

import asyncio
import os
from near_receipt.client import ReceiptClient
from near_receipt.receipt import ReceiptManager

# Configuration
MAINNET_RPC_URL = "https://rpc.mainnet.near.org"
RECEIPT_ID = os.getenv("NEAR_RECEIPT_ID", "9Lq5jZ9v8L1QZvW3kG2c1HvR2p6u9oX3vK6r6sDz9w6u")

async def main():
    """Fetch a receipt by its ID and print its details."""
    # Initialize the ReceiptClient with mainnet RPC
    client = ReceiptClient(url=MAINNET_RPC_URL, metadata_path=".near_receipts_mainnet.json")
    receipt_manager = ReceiptManager(client)

    try:
        print(f"Fetching receipt with ID: {RECEIPT_ID}...")
        receipt = await receipt_manager.get_receipt(receipt_id=RECEIPT_ID)

        if receipt:
            print("✅ Receipt found!")
            print(f"Receipt ID: {receipt.receipt_id}")
            print(f"Signer ID: {receipt.signer_id}")
            print(f"Receiver ID: {receipt.receiver_id}")
            print(f"Block Height: {receipt.block_height}")
            print(f"Created At: {receipt.created_at}")
            print(f"Status: {receipt.status}")
            print(f"Parent Receipt ID: {receipt.parent_receipt_id}")
            print(f"Actions: {receipt.actions}")
            print(f"Outcome: {receipt.outcome}")
        else:
            print(f"❌ Receipt with ID '{RECEIPT_ID}' not found on the NEAR blockchain.")
            print("This may be due to the receipt not existing or not being finalized yet.")

    except Exception as e:
        print(f"❌ Error fetching receipt: {e}")
        return

if __name__ == "__main__":
    asyncio.run(main())
