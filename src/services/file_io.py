import yaml
from typing import List
from src.core.models import Voicing

class FileIOService:
    @staticmethod
    def save_progression(voicings: List[Voicing], filepath: str):
        """
        Serializes a list of Voicing objects to a YAML file.
        Uses Pydantic's model_dump to get raw python dicts.
        """
        data = [v.model_dump() for v in voicings]
        with open(filepath, 'w') as f:
            yaml.safe_dump(data, f, sort_keys=False)

    @staticmethod
    def load_progression(filepath: str) -> List[Voicing]:
        """
        Reads a YAML file and deserializes it back into Voicing objects.
        Validates the data using Pydantic.
        """
        with open(filepath, 'r') as f:
            data = yaml.safe_load(f)
            
        if not data:
            return []
            
        # Pydantic will automatically validate the incoming dictionary 
        # and cast string keys back to int keys as specified by dict[int, int]
        return [Voicing(**item) for item in data]
