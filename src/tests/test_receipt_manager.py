import pytest
from unittest.mock import AsyncMock
from near_receipt.receipt import ReceiptManager
from near_receipt.types import Receipt

@pytest.mark.asyncio
async def test_get_receipt_non_existent(test_client: AsyncMock):
    """Test that get_receipt returns None for a non-existent receipt ID."""
    # Arrange
    receipt_manager = ReceiptManager(client=test_client)
    
    # Mock the client's get_receipt to return None for non-existent receipt
    test_client.get_receipt = AsyncMock(return_value=None)

    # Act
    result = await receipt_manager.get_receipt(receipt_id="non_existent_receipt_id")

    # Assert
    assert result is None
    test_client.get_receipt.assert_awaited_once_with("non_existent_receipt_id")

@pytest.mark.asyncio
async def test_archive_idempotency_and_json_state(test_client: AsyncMock):
    """Test that archive method is idempotent and correctly updates JSON file state."""
    # Arrange
    receipt_manager = ReceiptManager(client=test_client)
    receipt_id = "test_receipt_id_123"
    
    # Mock metadata_manager to simulate file I/O
    mock_metadata = AsyncMock(spec=MetadataManager)
    mock_metadata.is_archived.return_value = False
    mock_metadata.archive.return_value = None
    mock_metadata.get_archived.return_value = set()
    
    # Replace client's metadata_manager with mock
    test_client.metadata_manager = mock_metadata

    # Act & Assert: First call should archive the receipt
    await receipt_manager.archive(receipt_id)
    mock_metadata.archive.assert_awaited_once_with(receipt_id)
    assert mock_metadata.is_archived(receipt_id) is True

    # Act & Assert: Second call should not archive again (idempotency)
    await receipt_manager.archive(receipt_id)
    assert mock_metadata.archive.call_count == 1  # Should not be called again

    # Act & Assert: Verify JSON file state after multiple calls
    archived_ids = await receipt_manager.get_archived_receipt_ids()
    assert receipt_id in archived_ids
