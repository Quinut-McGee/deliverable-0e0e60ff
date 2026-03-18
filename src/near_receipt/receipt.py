from typing import Optional, List, Set
from .client import ReceiptClient
from .types import Receipt, Transaction
from .metadata import MetadataManager

class ReceiptManager:
    """
    Manages receipt lifecycle operations with CRUD functionality and local metadata persistence.
    
    Integrates with NEAR JSON-RPC API through ReceiptClient and maintains local metadata
    for archived receipt IDs to avoid duplicates.
    """

    def __init__(self, client: ReceiptClient):
        """
        Initialize the ReceiptManager with a ReceiptClient.
        
        Args:
            client: An instance of ReceiptClient for interacting with NEAR network.
        """
        self.client = client

    async def submit_transaction(
        self,
        signer_id: str,
        receiver_id: str,
        actions: List[dict],
        private_key: str,
        finality: str = "final"
    ) -> Optional[Transaction]:
        """
        Submit a new transaction and return the resulting transaction object.
        
        Args:
            signer_id: Account ID of the transaction signer.
            receiver_id: Account ID of the transaction receiver.
            actions: List of actions to include in the transaction.
            private_key: Private key for signing the transaction.
            finality: Finality level for the transaction ("final", "optimistic", etc.).
            
        Returns:
            The Transaction object if successful, None otherwise.
        """
        return await self.client.submit_transaction(
            signer_id=signer_id,
            receiver_id=receiver_id,
            actions=actions,
            private_key=private_key,
            finality=finality
        )

    async def get_receipt(self, receipt_id: str) -> Optional[Receipt]:
        """
        Retrieve a specific receipt by its ID.
        
        Args:
            receipt_id: The ID of the receipt to retrieve.
            
        Returns:
            The Receipt object if found, None otherwise.
        """
        return await self.client.get_receipt(receipt_id)

    async def list_receipts(self, receipt_ids: List[str]) -> List[Receipt]:
        """
        Retrieve multiple receipts by their IDs.
        
        Args:
            receipt_ids: List of receipt IDs to retrieve.
            
        Returns:
            List of Receipt objects.
        """
        return await self.client.get_receipts(receipt_ids)

    async def archive(self, receipt_id: str) -> None:
        """
        Mark a receipt as archived in local metadata.
        
        Args:
            receipt_id: The receipt ID to archive.
        """
        if not receipt_id:
            raise ValueError("Receipt ID cannot be empty")
        await self.client.metadata_manager.archive(receipt_id)

    async def is_archived(self, receipt_id: str) -> bool:
        """
        Check if a receipt ID is already archived.
        
        Args:
            receipt_id: The receipt ID to check.
            
        Returns:
            True if the receipt ID is archived, False otherwise.
        """
        return self.client.metadata_manager.is_archived(receipt_id)

    async def get_archived_receipt_ids(self) -> Set[str]:
        """
        Retrieve the set of all archived receipt IDs.
        
        Returns:
            A set of archived receipt IDs.
        """
        return self.client.metadata_manager.get_archived()
