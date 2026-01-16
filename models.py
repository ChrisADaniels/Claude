"""
Data models for staff allocation and resource management.
"""

from dataclasses import dataclass, asdict, field
from typing import Dict, List, Optional
from datetime import datetime


@dataclass
class Staff:
    """Represents a staff member with their weekly capacity."""
    name: str
    capacity: float = 40.0  # Default 40 hours per week
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Staff':
        """Create Staff instance from dictionary."""
        return cls(**data)


@dataclass
class Project:
    """Represents a project."""
    name: str
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Project':
        """Create Project instance from dictionary."""
        return cls(**data)


@dataclass
class Allocation:
    """Represents an allocation of staff hours to a project."""
    staff_name: str
    project_name: str
    hours: float
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Allocation':
        """Create Allocation instance from dictionary."""
        return cls(**data)


class AllocationData:
    """Container for all allocation data."""

    def __init__(self):
        self.staff: Dict[str, Staff] = {}
        self.projects: Dict[str, Project] = {}
        self.allocations: List[Allocation] = []

    def to_dict(self) -> dict:
        """Convert all data to dictionary for JSON serialization."""
        return {
            'staff': {name: staff.to_dict() for name, staff in self.staff.items()},
            'projects': {name: project.to_dict() for name, project in self.projects.items()},
            'allocations': [alloc.to_dict() for alloc in self.allocations]
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'AllocationData':
        """Create AllocationData instance from dictionary."""
        instance = cls()
        instance.staff = {
            name: Staff.from_dict(staff_data)
            for name, staff_data in data.get('staff', {}).items()
        }
        instance.projects = {
            name: Project.from_dict(proj_data)
            for name, proj_data in data.get('projects', {}).items()
        }
        instance.allocations = [
            Allocation.from_dict(alloc_data)
            for alloc_data in data.get('allocations', [])
        ]
        return instance

    def add_staff(self, name: str, capacity: float = 40.0) -> bool:
        """Add a staff member. Returns True if added, False if already exists."""
        if name in self.staff:
            return False
        self.staff[name] = Staff(name=name, capacity=capacity)
        return True

    def remove_staff(self, name: str) -> bool:
        """Remove a staff member and their allocations. Returns True if removed."""
        if name not in self.staff:
            return False
        # Remove all allocations for this staff member
        self.allocations = [a for a in self.allocations if a.staff_name != name]
        del self.staff[name]
        return True

    def add_project(self, name: str) -> bool:
        """Add a project. Returns True if added, False if already exists."""
        if name in self.projects:
            return False
        self.projects[name] = Project(name=name)
        return True

    def remove_project(self, name: str) -> bool:
        """Remove a project and its allocations. Returns True if removed."""
        if name not in self.projects:
            return False
        # Remove all allocations for this project
        self.allocations = [a for a in self.allocations if a.project_name != name]
        del self.projects[name]
        return True

    def set_allocation(self, staff_name: str, project_name: str, hours: float) -> Optional[str]:
        """
        Set or update an allocation.
        Returns None on success, error message on failure.
        """
        if staff_name not in self.staff:
            return f"Staff member '{staff_name}' not found"
        if project_name not in self.projects:
            return f"Project '{project_name}' not found"
        if hours < 0:
            return "Hours cannot be negative"

        # Check if allocation already exists
        for allocation in self.allocations:
            if allocation.staff_name == staff_name and allocation.project_name == project_name:
                allocation.hours = hours
                allocation.updated_at = datetime.now().isoformat()
                return None

        # Create new allocation
        self.allocations.append(Allocation(
            staff_name=staff_name,
            project_name=project_name,
            hours=hours
        ))
        return None

    def remove_allocation(self, staff_name: str, project_name: str) -> bool:
        """Remove an allocation. Returns True if removed."""
        original_length = len(self.allocations)
        self.allocations = [
            a for a in self.allocations
            if not (a.staff_name == staff_name and a.project_name == project_name)
        ]
        return len(self.allocations) < original_length

    def get_staff_allocations(self, staff_name: str) -> List[Allocation]:
        """Get all allocations for a specific staff member."""
        return [a for a in self.allocations if a.staff_name == staff_name]

    def get_project_allocations(self, project_name: str) -> List[Allocation]:
        """Get all allocations for a specific project."""
        return [a for a in self.allocations if a.project_name == project_name]

    def get_staff_total_hours(self, staff_name: str) -> float:
        """Get total allocated hours for a staff member."""
        return sum(a.hours for a in self.get_staff_allocations(staff_name))

    def get_project_total_hours(self, project_name: str) -> float:
        """Get total allocated hours for a project."""
        return sum(a.hours for a in self.get_project_allocations(project_name))

    def is_over_allocated(self, staff_name: str) -> bool:
        """Check if a staff member is over-allocated."""
        if staff_name not in self.staff:
            return False
        total_hours = self.get_staff_total_hours(staff_name)
        return total_hours > self.staff[staff_name].capacity
