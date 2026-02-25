import os
import yaml
from typing import List, Optional
from src.core.database import get_session, DBChordShape, Base, engine
from src.core.models import ChordShape, Voicing

# Define the standard tuning notes for the open strings (6=Low E -> 1=High E)
# Using a flat chromatic scale for simplicity, though real music theory distinguishes E# from F.
CHROMATIC_SCALE = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# Open string notes (0 fret)
OPEN_STRINGS = {
    6: "E",
    5: "A",
    4: "D",
    3: "G",
    2: "B",
    1: "E"
}

def get_fret_for_note(string_num: int, target_note: str) -> int:
    """
    Calculates the exact fret number required to play `target_note` on `string_num`.
    Returns the lowest possible fret (0-11).
    """
    open_note = OPEN_STRINGS[string_num]
    open_index = CHROMATIC_SCALE.index(open_note)
    target_index = CHROMATIC_SCALE.index(target_note)
    
    # Calculate distance counting up the fretboard
    distance = (target_index - open_index) % 12
    return distance


class ChordService:
    def __init__(self):
        # Ensure tables exist
        Base.metadata.create_all(bind=engine)
        # Store the default seed path for appending later
        self.seed_yaml_path = os.path.join(os.path.dirname(__file__), "..", "data", "seed_chords.yaml")

    def seed_database(self, yaml_path: Optional[str] = None):
        """Reads the yaml file and completely repopulates the chord_shapes table."""
        path_to_use = yaml_path or self.seed_yaml_path
        if not os.path.exists(path_to_use):
            raise FileNotFoundError(f"Cannot find {path_to_use}")
            
        with open(path_to_use, 'r') as file:
            data = yaml.safe_load(file) or []
            
        session = get_session()
        try:
            # Clear existing data for a fresh seed
            session.query(DBChordShape).delete()
            
            for item in data:
                string_offsets_raw = item.get('string_offsets') or {}
                string_offsets = {str(k): v for k, v in string_offsets_raw.items()}
                
                intervals_raw = item.get('intervals') or {}
                intervals = {str(k): v for k, v in intervals_raw.items()}
                
                db_shape = DBChordShape(
                    name=item['name'],
                    root_string=item['root_string'],
                    string_offsets=string_offsets,
                    intervals=intervals
                )
                session.add(db_shape)
                
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def add_shape(self, shape: ChordShape):
        """Adds a new shape directly to the DB and appends to the YAML file."""
        session = get_session()
        try:
            # 1. Save to SQLite
            db_shape = DBChordShape(
                name=shape.name,
                root_string=shape.root_string,
                string_offsets={str(k): v for k, v in shape.string_offsets.items()},
                intervals={str(k): v for k, v in shape.intervals.items()} if shape.intervals else {}
            )
            session.add(db_shape)
            session.commit()
            
            # 2. Append to YAML file to persist it cross-session
            yaml_dict = {
                "name": shape.name,
                "root_string": shape.root_string,
                "string_offsets": shape.string_offsets,
                "intervals": shape.intervals
            }
            # yaml.safe_dump requires a list block to append cleanly
            with open(self.seed_yaml_path, 'a') as file:
                yaml.safe_dump([yaml_dict], file, sort_keys=False)
                
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def update_shape(self, original_name: str, new_shape: ChordShape):
        """Updates an existing shape in the SQLite DB and overwrites it in the YAML file."""
        session = get_session()
        try:
            # 1. Update SQLite
            db_shape = session.query(DBChordShape).filter(DBChordShape.name == original_name).first()
            if not db_shape:
                raise ValueError(f"Shape '{original_name}' not found in database.")
                
            db_shape.name = new_shape.name
            db_shape.root_string = new_shape.root_string
            db_shape.string_offsets = {str(k): v for k, v in new_shape.string_offsets.items()}
            db_shape.intervals = {str(k): v for k, v in new_shape.intervals.items()} if new_shape.intervals else {}
            session.commit()
            
            # 2. Update YAML
            with open(self.seed_yaml_path, 'r') as file:
                data = yaml.safe_load(file) or []
                
            for idx, item in enumerate(data):
                if item.get("name") == original_name:
                    data[idx] = {
                        "name": new_shape.name,
                        "root_string": new_shape.root_string,
                        "string_offsets": new_shape.string_offsets,
                        "intervals": new_shape.intervals
                    }
                    break
                    
            with open(self.seed_yaml_path, 'w') as file:
                yaml.safe_dump(data, file, sort_keys=False)
                
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_all_shapes(self) -> List[ChordShape]:
        """Returns all abstract chord shapes from the database."""
        session = get_session()
        try:
            db_shapes = session.query(DBChordShape).all()
            result = []
            for db_s in db_shapes:
                # Convert string keys back to ints for Pydantic
                offsets = {int(k): v for k, v in db_s.string_offsets.items()}
                intervals = {int(k): v for k, v in db_s.intervals.items()} if db_s.intervals else None
                
                shape = ChordShape(
                    name=db_s.name,
                    root_string=db_s.root_string,
                    string_offsets=offsets,
                    intervals=intervals
                )
                result.append(shape)
            return result
        finally:
            session.close()

    def get_shape_by_name(self, name: str) -> Optional[ChordShape]:
        session = get_session()
        try:
            db_s = session.query(DBChordShape).filter(DBChordShape.name == name).first()
            if not db_s:
                return None
            offsets = {int(k): v for k, v in db_s.string_offsets.items()}
            intervals = {int(k): v for k, v in db_s.intervals.items()} if db_s.intervals else None
            return ChordShape(name=db_s.name, root_string=db_s.root_string, string_offsets=offsets, intervals=intervals)
        finally:
            session.close()

    def generate_voicing(self, shape: ChordShape, target_root_note: str) -> Voicing:
        """
        Takes an abstract shape (e.g., 'E Major Barre') and a target note (e.g., 'A')
        and calculates the absolute playing frets.
        """
        # 1. Find the fret that plays the target note on the shape's designated root string
        base_fret = get_fret_for_note(shape.root_string, target_root_note)
        
        # If it's a barre chord that wraps past the 12th fret, we can keep it low or high
        # For simplicity, we just use the 0-11 calculation.
        
        # 2. Iterate through the shape's relative offsets and add the base fret
        absolute_frets = {}
        for string_num, offset in shape.string_offsets.items():
            if offset is None or offset < 0:
                absolute_frets[string_num] = None  # Muted string
            else:
                absolute_frets[string_num] = base_fret + offset
                
        # 3. Compile and return the concrete Voicing
        return Voicing(
            chord_name=f"{target_root_note} {shape.name}",
            frets=absolute_frets,
            intervals=shape.intervals
        )
