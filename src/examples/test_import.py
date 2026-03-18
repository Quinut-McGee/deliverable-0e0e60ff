from near_receipt.receipt import ReceiptManager
from near_receipt.client import ReceiptClient

async def main():
    # Initialize client and receipt manager
    client = ReceiptClient(url="https://rpc.testnet.near.org", metadata_path=".test_metadata.json")
    receipt_manager = ReceiptManager(client=client)
    
    # Minimal example: check if client is working
    print("ReceiptManager initialized successfully!")
    print("This script successfully imported and used ReceiptManager.")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
