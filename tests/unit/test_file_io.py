import pytest
from src.core.models import Voicing
from src.services.file_io import FileIOService

def test_save_and_load_progression(tmp_path):
    # 1. Arrange test data
    v1 = Voicing(
        chord_name="A Major",
        frets={6: None, 5: 0, 4: 2, 3: 2, 2: 2, 1: 0},
        intervals={5: "R", 4: "5", 3: "R", 2: "3", 1: "5"}
    )
    v2 = Voicing(
        chord_name="D minor",
        frets={6: None, 5: None, 4: 0, 3: 2, 2: 3, 1: 1},
        intervals={4: "R", 3: "5", 2: "R", 1: "b3"}
    )
    
    progression = [v1, v2]
    test_file = tmp_path / "test_progression.yaml"
    
    # 2. Act: Save
    FileIOService.save_progression(progression, str(test_file))
    
    assert test_file.exists()
    
    # 3. Act: Load
    loaded = FileIOService.load_progression(str(test_file))
    
    # 4. Assert
    assert len(loaded) == 2
    
    # Check that Pydantic correctly reconstructed everything with correct types
    assert loaded[0].chord_name == "A Major"
    assert loaded[0].frets == {6: None, 5: 0, 4: 2, 3: 2, 2: 2, 1: 0}
    assert loaded[0].intervals == {5: "R", 4: "5", 3: "R", 2: "3", 1: "5"}
    
    assert loaded[1].chord_name == "D minor"
    assert loaded[1].frets == {6: None, 5: None, 4: 0, 3: 2, 2: 3, 1: 1}
    assert loaded[1].intervals == {4: "R", 3: "5", 2: "R", 1: "b3"}
