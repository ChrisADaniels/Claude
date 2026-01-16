"""
Storage layer for persisting allocation data to JSON files.
"""

import json
import os
from typing import Optional
from models import AllocationData


class Storage:
    """Handles loading and saving allocation data to JSON."""

    def __init__(self, filepath: str = 'allocations.json'):
        self.filepath = filepath

    def load(self) -> AllocationData:
        """Load allocation data from JSON file. Returns empty data if file doesn't exist."""
        if not os.path.exists(self.filepath):
            return AllocationData()

        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return AllocationData.from_dict(data)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not load {self.filepath}: {e}")
            print("Starting with empty data.")
            return AllocationData()

    def save(self, data: AllocationData) -> bool:
        """Save allocation data to JSON file. Returns True on success."""
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(data.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error: Could not save to {self.filepath}: {e}")
            return False

    def backup(self, backup_suffix: str = '.backup') -> bool:
        """Create a backup of the current data file. Returns True on success."""
        if not os.path.exists(self.filepath):
            return False

        backup_path = self.filepath + backup_suffix
        try:
            with open(self.filepath, 'r', encoding='utf-8') as src:
                with open(backup_path, 'w', encoding='utf-8') as dst:
                    dst.write(src.read())
            return True
        except IOError as e:
            print(f"Error: Could not create backup: {e}")
            return False
