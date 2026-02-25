import os
import pytest
from src.core.database import get_session, DBChordShape, Base, engine
from src.services.chord_service import ChordService

# Setup an in-memory SQLite database specifically for testing
@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    # Teardown
    Base.metadata.drop_all(bind=engine)

def test_seed_and_query_database(tmp_path):
    """Verifies that we can write a mock YAML file, parse it, and save it to SQLite."""
    # 1. Create a mock YAML file
    yaml_content = """
    - name: "Test Shape"
      root_string: 5
      string_offsets:
        6: null
        5: 0
        4: 2
        3: 2
        2: 2
        1: 0
      intervals:
        5: "R"
        4: "5"
    """
    yaml_file = tmp_path / "test_chords.yaml"
    yaml_file.write_text(yaml_content)
    
    # 2. Seed the database
    service = ChordService()
    service.seed_database(str(yaml_file))
    
    # 3. Verify it was saved correctly in the DB
    session = get_session()
    db_shape = session.query(DBChordShape).filter(DBChordShape.name == "Test Shape").first()
    
    assert db_shape is not None
    assert db_shape.root_string == 5
    # SQLite JSON extracts keep keys as strings
    assert db_shape.string_offsets == {"6": None, "5": 0, "4": 2, "3": 2, "2": 2, "1": 0}
    assert db_shape.intervals == {"5": "R", "4": "5"}
    session.close()

def test_generate_voicing():
    """Verifies that abstract shapes are correctly mapped to absolute positions based on the root note."""
    service = ChordService()
    
    # Create the abstract E Major Barre Shape (relative)
    from src.core.models import ChordShape
    e_shape = ChordShape(
        name="Major (E Shape)",
        root_string=6,
        string_offsets={6: 0, 5: 2, 4: 2, 3: 1, 2: 0, 1: 0}
    )
    
    # 1. Test shifting to 'A' (which is fret 5 on the 6th string)
    a_maj = service.generate_voicing(e_shape, "A")
    assert a_maj.frets == {6: 5, 5: 7, 4: 7, 3: 6, 2: 5, 1: 5}
    assert a_maj.chord_name == "A Major (E Shape)"
    
    # 2. Test shifting to 'G' (which is fret 3 on the 6th string)
    g_maj = service.generate_voicing(e_shape, "G")
    assert g_maj.frets == {6: 3, 5: 5, 4: 5, 3: 4, 2: 3, 1: 3}
