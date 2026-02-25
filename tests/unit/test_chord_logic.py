import pytest
from src.core.models import Voicing

def get_fret_bounds(voicing: Voicing) -> tuple[int, int]:
    """
    Calculates the minimum and maximum frets to draw for a given Voicing.
    Returns (min_fret, max_fret).
    If the chord contains only open strings or muted strings, returns (1, 4) or (1, 5) as a default box.
    """
    played_frets = [f for f in voicing.frets.values() if f is not None and f > 0]
    
    if not played_frets:
        return (1, 5) # Default open position box
        
    min_f = min(played_frets)
    max_f = max(played_frets)
    
    # If it's an open chord (contains open strings and low frets)
    if min_f <= 2:
        return (1, max(max_f, 4))
        
    # If it's a barre chord higher up the neck, give it a 4-fret or 5-fret span
    span = max_f - min_f
    if span < 3:
        # Pad it out so the box is at least 4 frets tall
        max_f = min_f + 3
        
    return (min_f, max_f)


def test_open_chord_bounds():
    # E Major open
    e_maj = Voicing(chord_name="E", frets={6: 0, 5: 2, 4: 2, 3: 1, 2: 0, 1: 0})
    assert get_fret_bounds(e_maj) == (1, 4)
    
def test_barre_chord_bounds():
    # A Major barre at 5th fret
    a_maj_barre = Voicing(chord_name="A", frets={6: 5, 5: 7, 4: 7, 3: 6, 2: 5, 1: 5})
    assert get_fret_bounds(a_maj_barre) == (5, 8)
    
def test_wide_stretch_bounds():
    # A weird wide chord
    wide = Voicing(chord_name="Stretch", frets={6: 5, 5: 9, 4: None, 3: None, 2: None, 1: None})
    assert get_fret_bounds(wide) == (5, 9)
    
def test_all_open_bounds():
    # Only open strings
    all_open = Voicing(chord_name="Open", frets={6: 0, 5: 0, 4: 0, 3: 0, 2: 0, 1: 0})
    assert get_fret_bounds(all_open) == (1, 5)
