import pytest
from unittest.mock import patch, MagicMock
import io
import json
import os

# Import the function
from lambda_function import process_nutritional_data_from_azurite  # replace 'your_module' with actual module name

# Sample CSV data for testing
SAMPLE_CSV = b"""Diet_type,Protein(g),Carbs(g),Fat(g)
Keto,100,50,70
Keto,120,60,80
Vegan,60,200,30
Vegan,70,220,40
"""

@patch("lambda_function.BlobServiceClient")  # patch the BlobServiceClient used in your function
def test_process_nutritional_data_from_azurite(mock_blob_service_client):
    # Mock blob client and download
    mock_blob_client = MagicMock()
    mock_blob_client.download_blob.return_value.readall.return_value = SAMPLE_CSV
    
    # Mock container client to return the blob client
    mock_container_client = MagicMock()
    mock_container_client.get_blob_client.return_value = mock_blob_client
    
    # Mock the blob service client to return the container client
    mock_blob_service_client.from_connection_string.return_value.get_container_client.return_value = mock_container_client

    # Ensure the simulated_nosql folder is cleaned before test
    if os.path.exists("simulated_nosql/results.json"):
        os.remove("simulated_nosql/results.json")
    
    # Call the function
    result_msg = process_nutritional_data_from_azurite()
    
    # Check return message
    assert result_msg == "Data processed and stored successfully."
    
    # Check that results.json exists
    assert os.path.exists("simulated_nosql/results.json")
    
    # Verify content of results.json
    with open("simulated_nosql/results.json", "r") as f:
        data = json.load(f)
    
    # We expect two diet types
    diet_types = {entry["Diet_type"] for entry in data}
    assert diet_types == {"Keto", "Vegan"}
    
    # Check calculated averages
    keto = next(d for d in data if d["Diet_type"] == "Keto")
    vegan = next(d for d in data if d["Diet_type"] == "Vegan")
    
    assert keto["Protein(g)"] == 110  # (100+120)/2
    assert keto["Carbs(g)"] == 55     # (50+60)/2
    assert keto["Fat(g)"] == 75       # (70+80)/2
    
    assert vegan["Protein(g)"] == 65  # (60+70)/2
    assert vegan["Carbs(g)"] == 210   # (200+220)/2
    assert vegan["Fat(g)"] == 35      # (30+40)/2
