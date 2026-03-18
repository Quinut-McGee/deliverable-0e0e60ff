import json
import os
from pathlib import Path
from typing import Set

class MetadataManager:
    """Manages local metadata for archived receipt IDs using JSON storage."""
    
    def __init__(self, metadata_path: str = None):
        """
        Initialize the MetadataManager.
        
        Args:
            metadata_path: Path to the metadata JSON file. Defaults to '.near_receipts.json' in the current directory.
        """
        self.metadata_path = Path(metadata_path) if metadata_path else Path(".near_receipts.json")
        self._ensure_file_exists()
        self._archived_ids: Set[str] = self._load_archived_ids()
    
    def _ensure_file_exists(self) -> None:
        """Ensure the metadata file exists, creating it if necessary."""
        if not self.metadata_path.exists():
            self.metadata_path.write_text(json.dumps({"archived_receipt_ids": []}), encoding="utf-8")
    
    def _load_archived_ids(self) -> Set[str]:
        """Load archived receipt IDs from the metadata file."""
        try:
            data = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            return set(data.get("archived_receipt_ids", []))
        except (json.JSONDecodeError, IOError) as e:
            raise RuntimeError(f"Failed to load metadata: {e}")
    
    def _save_archived_ids(self) -> None:
        """Save the current set of archived receipt IDs to the metadata file."""
        try:
            with open(self.metadata_path, "w", encoding="utf-8") as f:
                json.dump({"archived_receipt_ids": list(self._archived_ids)}, f, indent=2)
        except IOError as e:
            raise RuntimeError(f"Failed to save metadata: {e}")
    
    def is_archived(self, receipt_id: str) -> bool:
        """
        Check if a receipt ID is already archived.
        
        Args:
            receipt_id: The receipt ID to check.
            
        Returns:
            True if the receipt ID is archived, False otherwise.
        """
        return receipt_id in self._archived_ids
    
    def archive(self, receipt_id: str) -> None:
        """
        Mark a receipt ID as archived.
        
        Args:
            receipt_id: The receipt ID to archive.
        """
        if not receipt_id:
            raise ValueError("Receipt ID cannot be empty")
        
        if receipt_id not in self._archived_ids:
            self._archived_ids.add(receipt_id)
            self._save_archived_ids()
    
    def get_archived(self) -> Set[str]:
        """
        Retrieve the set of all archived receipt IDs.
        
        Returns:
            A set of archived receipt IDs.
        """
        return self._archived_ids.copy()
