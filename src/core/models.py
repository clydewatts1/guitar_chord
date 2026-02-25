from typing import List, Optional, Dict
from pydantic import BaseModel, ConfigDict

class ChordShape(BaseModel):
    """
    Represents the template geometry of a chord (e.g., the 'E shape' barre chord).
    This only stores the relative fret offsets used to define the shape.
    """
    name: str  # Example: "E Shape Barre", "Open C", "Shell 7th (Root 6)"
    
    # string offsets define the relative shape.
    # Key is string number (1=high E, 6=low E), Value is the relative fret offset.
    # A value of None or -1 could represent a muted string.
    # Example for E major shape: {6: 0, 5: 2, 4: 2, 3: 1, 2: 0, 1: 0}
    string_offsets: Dict[int, Optional[int]]
    
    # Intervals for each string relative to the root (e.g., {6: "R", 5: "5", 4: "R", 3: "3", 2: "5", 1: "R"})
    intervals: Optional[Dict[int, str]] = None
    
    # Information about the root note string, useful for calculating absolute inversions
    root_string: int

    model_config = ConfigDict(extra='forbid')


class Voicing(BaseModel):
    """
    Represents a concrete instance of a chord played at a specific position on the neck.
    Combines a name (e.g., 'A7') with the absolute frets to play.
    """
    chord_name: str # e.g., "A7", "Cmaj", "G/B"
    
    # Absolute frets played on each string (1=high E, 6=low E). None = string skipped/muted.
    frets: Dict[int, Optional[int]]
    
    # Intervals for each string being played (e.g., "R", "b3", "5", "b7")
    intervals: Optional[Dict[int, str]] = None
    
    # Which finger plays which string (optional, useful for diagrams)
    # Key is string number, Value is finger number (1=Index, 4=Pinky, 0=Thumb, None/TBD)
    fingering: Optional[Dict[int, Optional[int]]] = None

    model_config = ConfigDict(extra='forbid')


class Progression(BaseModel):
    """
    Represents an ordered list of Voicing objects, primarily used for serializing user state.
    """
    name: str = "My Progression"
    chords: List[Voicing]

    model_config = ConfigDict(extra='forbid')
