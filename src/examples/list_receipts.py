#!/usr/bin/env python3
"""
Example script to list recent receipts for a given account ID on NEAR testnet.

This script demonstrates how to use the ReceiptClient to fetch up to 100 recent receipts
for a specified account ID. It prints the receipt ID and status for each receipt.
The script validates with testnet data and handles errors gracefully.
"""

import asyncio
import os
from near_receipt.client import ReceiptClient
from near_receipt.receipt import ReceiptManager

# Configuration
TESTNET_RPC_URL = "https://rpc.testnet.near.org"
ACCOUNT_ID = os.getenv("NEAR_ACCOUNT_ID", "testnet")
MAX_RECEIPTS = 100

async def list_recent_receipts(account_id: str, rpc_url: str = TESTNET_RPC_URL, max_receipts: int = MAX_RECEIPTS):
    """Fetch and list recent receipts for a given account ID."""
    # Initialize the ReceiptClient with testnet RPC
    client = ReceiptClient(url=rpc_url, metadata_path=".near_receipts_testnet.json")
    receipt_manager = ReceiptManager(client)

    try:
        print(f"Fetching up to {max_receipts} recent receipts for account: {account_id}...")
        
        # Query the NEAR RPC for receipts associated with the account
        response = await client._http_client.post(
            rpc_url,
            json={
                "jsonrpc": "2.0",
                "id": "1",
                "method": "view_receipts",
                "params": {
                    "account_id": account_id,
                    "limit": max_receipts
                }
            }
        )
        response.raise_for_status()
        data = response.json()

        if "result" not in data or "receipts" not in data["result"]:
            print("❌ No receipts found for the given account ID.")
            return

        receipts = data["result"]["receipts"]
        if not receipts:
            print("❌ No receipts found for the given account ID.")
            return

        print(f"✅ Found {len(receipts)} receipt(s):")
        for receipt in receipts:
            receipt_id = receipt.get("receipt_id", "N/A")
            status = receipt.get("status", "unknown")
            print(f"  - Receipt ID: {receipt_id}")
            print(f"    Status: {status}")

    except Exception as e:
        print(f"❌ Error fetching receipts: {e}")
        return

async def main():
    """Main function to list recent receipts for the account ID."""
    await list_recent_receipts(account_id=ACCOUNT_ID, rpc_url=TESTNET_RPC_URL, max_receipts=MAX_RECEIPTS)

if __name__ == "__main__":
    asyncio.run(main())
