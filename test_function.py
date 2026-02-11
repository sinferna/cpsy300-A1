import pytest
from unittest.mock import patch, MagicMock
import io
import json
import os

from lambda_function import process_nutritional_data_from_azurite

SAMPLE_CSV = b"""Diet_type,Protein(g),Carbs(g),Fat(g)
Keto,100,50,70
Keto,120,60,80
Vegan,60,200,30
Vegan,70,220,40
"""

@patch("lambda_function.BlobServiceClient")
def test_process_nutritional_data_from_azurite(mock_blob_service_client):
    mock_blob_client = MagicMock()
    mock_blob_client.download_blob.return_value.readall.return_value = SAMPLE_CSV

    mock_container_client = MagicMock()
    mock_container_client.get_blob_client.return_value = mock_blob_client

    mock_blob_service_client.from_connection_string.return_value.get_container_client.return_value = mock_container_client

    if os.path.exists("simulated_nosql/results.json"):
        os.remove("simulated_nosql/results.json")

    result = process_nutritional_data_from_azurite()

    assert result == "Data processed and stored successfully."
    assert os.path.exists("simulated_nosql/results.json")

    with open("simulated_nosql/results.json") as f:
        data = json.load(f)

    diet_types = {entry["Diet_type"] for entry in data}
    assert diet_types == {"Keto", "Vegan"}
