import pytest
from unittest.mock import AsyncMock
from near_receipt.client import ReceiptClient
from near_receipt.receipt import ReceiptManager
from near_receipt.metadata import MetadataManager

@pytest.fixture
async def test_client():
    """Async fixture to provide a test ReceiptClient with mocked dependencies."""
    # Mock MetadataManager to prevent file I/O
    mock_metadata = AsyncMock(spec=MetadataManager)
    mock_metadata.is_archived.return_value = False
    mock_metadata.archive.return_value = None
    mock_metadata.get_archived.return_value = set()

    # Create a test client with the mocked metadata
    client = ReceiptClient(url="http://localhost:3030", metadata_path=".test_metadata.json")
    client.metadata_manager = mock_metadata

    # Mock the HTTP client's post method
    client._http_client = AsyncMock()
    client._http_client.post = AsyncMock()

    yield client

    # Clean up
    await client._http_client.aclose()
