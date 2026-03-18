from typing import Optional, List
from httpx import AsyncClient, AsyncHTTPTransport, HTTPStatusError
from pydantic import ValidationError
from near_api_py import JsonRpcClient, KeyPair
from .types import Receipt, Transaction
from .metadata import MetadataManager
from .exceptions import ReceiptError

class ReceiptClient:
    """
    Client for interacting with NEAR JSON-RPC API for receipt operations.
    
    Provides methods to fetch receipts, transactions, and submit new transactions.
    Handles async errors and integrates with local metadata for archiving.
    """

    def __init__(self, url: str = "https://rpc.mainnet.near.org", metadata_path: str = None):
        """
        Initialize the ReceiptClient.
        
        Args:
            url: NEAR JSON-RPC endpoint URL.
            metadata_path: Path to local metadata file for archived receipt IDs.
        """
        self.url = url
        self.json_rpc_client = JsonRpcClient(url)
        self.metadata_manager = MetadataManager(metadata_path)
        self._http_client = AsyncClient(
            transport=AsyncHTTPTransport(retries=3),
            timeout=30.0
        )

    async def get_receipt(self, receipt_id: str) -> Optional[Receipt]:
        """
        Retrieve a specific receipt by its ID.
        
        Args:
            receipt_id: The ID of the receipt to retrieve.
            
        Returns:
            The Receipt object if found, None otherwise.
            
        Raises:
            ReceiptError: If the request fails or the receipt is invalid.
        """
        if not receipt_id:
            raise ValueError("Receipt ID cannot be empty")

        try:
            response = await self._http_client.post(
                self.url,
                json={
                    "jsonrpc": "2.0",
                    "id": "1",
                    "method": "query",
                    "params": {
                        "request_type": "view_receipt",
                        "finality": "final",
                        "receipt_id": receipt_id
                    }
                }
            )
            response.raise_for_status()
            data = response.json()

            if "result" not in data or "receipt" not in data["result"]:
                return None

            receipt_data = data["result"]["receipt"]
            # Parse block_timestamp from nanoseconds
            receipt_data["block_timestamp"] = receipt_data.get("block_timestamp", 0)
            receipt_data["created_at"] = receipt_data.get("block_timestamp", 0)

            try:
                receipt = Receipt(**receipt_data)
                return receipt
            except ValidationError as e:
                raise ReceiptError(f"Invalid receipt data: {e}")

        except HTTPStatusError as e:
            raise ReceiptError(f"HTTP error retrieving receipt: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            raise ReceiptError(f"Failed to retrieve receipt {receipt_id}: {e}")

    async def get_receipts(self, receipt_ids: List[str]) -> List[Receipt]:
        """
        Retrieve multiple receipts by their IDs.
        
        Args:
            receipt_ids: List of receipt IDs to retrieve.
            
        Returns:
            List of Receipt objects.
            
        Raises:
            ReceiptError: If any request fails.
        """
        if not receipt_ids:
            return []

        receipts = []
        for receipt_id in receipt_ids:
            try:
                receipt = await self.get_receipt(receipt_id)
                if receipt:
                    receipts.append(receipt)
            except ReceiptError as e:
                # Skip individual errors and continue
                print(f"Failed to fetch receipt {receipt_id}: {e}")
                continue

        return receipts

    async def submit_transaction(
        self,
        signer_id: str,
        receiver_id: str,
        actions: List[dict],
        private_key: str,
        finality: str = "final"
    ) -> Optional[Transaction]:
        """
        Submit a new transaction to the NEAR network.
        
        Args:
            signer_id: Account ID of the transaction signer.
            receiver_id: Account ID of the transaction receiver.
            actions: List of actions to include in the transaction.
            private_key: Private key for signing the transaction.
            finality: Finality level for the transaction ("final", "optimistic", etc.).
            
        Returns:
            The Transaction object if successful, None otherwise.
            
        Raises:
            ReceiptError: If the transaction submission fails.
        """
        if not signer_id or not receiver_id or not actions:
            raise ValueError("Signer ID, receiver ID, and actions are required")

        try:
            # Create key pair from private key
            key_pair = KeyPair.from_string(private_key)

            # Prepare transaction
            transaction = await self.json_rpc_client.send_transaction(
                signer_id=signer_id,
                receiver_id=receiver_id,
                actions=actions,
                key_pair=key_pair,
                finality=finality
            )

            # Extract transaction hash and receipt IDs
            transaction_hash = transaction["transaction"]["hash"]
            receipt_ids = [r["receipt_id"] for r in transaction["receipts"]]

            # Wait for transaction outcome
            await self._wait_for_transaction_outcome(transaction_hash)

            # Fetch the transaction details
            result = await self.get_transaction_by_hash(transaction_hash)
            if not result:
                raise ReceiptError(f"Transaction {transaction_hash} not found after submission")

            # Archive receipt IDs if not already archived
            for receipt_id in receipt_ids:
                if not self.metadata_manager.is_archived(receipt_id):
                    self.metadata_manager.archive(receipt_id)

            return result

        except Exception as e:
            raise ReceiptError(f"Failed to submit transaction: {e}")

    async def get_transaction_by_hash(self, transaction_hash: str) -> Optional[Transaction]:
        """
        Retrieve a transaction by its hash.
        
        Args:
            transaction_hash: The hash of the transaction to retrieve.
            
        Returns:
            The Transaction object if found, None otherwise.
        """
        try:
            response = await self._http_client.post(
                self.url,
                json={
                    "jsonrpc": "2.0",
                    "id": "1",
                    "method": "tx",
                    "params": [transaction_hash]
                }
            )
            response.raise_for_status()
            data = response.json()

            if "result" not in data or "transaction" not in data["result"]:
                return None

            tx_data = data["result"]["transaction"]
            tx_data["block_timestamp"] = tx_data.get("block_timestamp", 0)
            tx_data["created_at"] = tx_data.get("block_timestamp", 0)

            try:
                transaction = Transaction(**tx_data)
                return transaction
            except ValidationError as e:
                raise ReceiptError(f"Invalid transaction data: {e}")

        except HTTPStatusError as e:
            raise ReceiptError(f"HTTP error retrieving transaction: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            raise ReceiptError(f"Failed to retrieve transaction {transaction_hash}: {e}")

    async def _wait_for_transaction_outcome(self, transaction_hash: str, timeout: int = 60) -> None:
        """
        Wait for a transaction to reach finality.
        
        Args:
            transaction_hash: Hash of the transaction to wait for.
            timeout: Maximum time to wait in seconds.
            
        Raises:
            ReceiptError: If timeout is reached or transaction fails.
        """
        import asyncio
        start_time = asyncio.get_event_loop().time()
        while asyncio.get_event_loop().time() - start_time < timeout:
            try:
                transaction = await self.get_transaction_by_hash(transaction_hash)
                if transaction and transaction.status in ("success", "failure", "incomplete"):
                    if transaction.status == "success":
                        return
                    elif transaction.status == "failure":
                        raise ReceiptError(f"Transaction {transaction_hash} failed")
                    else:
                        # Incomplete - continue waiting
                        await asyncio.sleep(1)
                        continue
            except Exception:
                await asyncio.sleep(1)
                continue
        raise ReceiptError(f"Timeout waiting for transaction {transaction_hash} outcome")
