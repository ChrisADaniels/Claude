#!/usr/bin/env python3
"""
Staff Allocation & Resource Management Tool
Command-line interface for tracking staff allocation across projects.
"""

import argparse
import sys
from typing import Optional
from storage import Storage
from models import AllocationData


class StaffTracker:
    """Main application class for staff tracking."""

    def __init__(self, storage_path: str = 'allocations.json'):
        self.storage = Storage(storage_path)
        self.data = self.storage.load()

    def save(self) -> bool:
        """Save current data to storage."""
        return self.storage.save(self.data)

    # Staff Management Commands

    def staff_add(self, name: str, capacity: float) -> int:
        """Add a staff member."""
        if self.data.add_staff(name, capacity):
            if self.save():
                print(f"✓ Added staff member: {name} (capacity: {capacity} hours/week)")
                return 0
            else:
                print("Error: Failed to save data")
                return 1
        else:
            print(f"Error: Staff member '{name}' already exists")
            return 1

    def staff_list(self) -> int:
        """List all staff members."""
        if not self.data.staff:
            print("No staff members found.")
            return 0

        print(f"\n{'Staff Member':<25} {'Capacity':<12} {'Allocated':<12} {'Available':<12} {'Status':<10}")
        print("-" * 75)

        for name, staff in sorted(self.data.staff.items()):
            allocated = self.data.get_staff_total_hours(name)
            available = staff.capacity - allocated
            status = "OVER" if self.data.is_over_allocated(name) else "OK"

            print(f"{name:<25} {staff.capacity:<12.1f} {allocated:<12.1f} {available:<12.1f} {status:<10}")

        print()
        return 0

    def staff_remove(self, name: str) -> int:
        """Remove a staff member."""
        if self.data.remove_staff(name):
            if self.save():
                print(f"✓ Removed staff member: {name}")
                return 0
            else:
                print("Error: Failed to save data")
                return 1
        else:
            print(f"Error: Staff member '{name}' not found")
            return 1

    # Project Management Commands

    def project_add(self, name: str) -> int:
        """Add a project."""
        if self.data.add_project(name):
            if self.save():
                print(f"✓ Added project: {name}")
                return 0
            else:
                print("Error: Failed to save data")
                return 1
        else:
            print(f"Error: Project '{name}' already exists")
            return 1

    def project_list(self) -> int:
        """List all projects."""
        if not self.data.projects:
            print("No projects found.")
            return 0

        print(f"\n{'Project Name':<30} {'Total Hours':<15} {'Staff Count':<15}")
        print("-" * 60)

        for name, project in sorted(self.data.projects.items()):
            total_hours = self.data.get_project_total_hours(name)
            staff_count = len(self.data.get_project_allocations(name))

            print(f"{name:<30} {total_hours:<15.1f} {staff_count:<15}")

        print()
        return 0

    def project_remove(self, name: str) -> int:
        """Remove a project."""
        if self.data.remove_project(name):
            if self.save():
                print(f"✓ Removed project: {name}")
                return 0
            else:
                print("Error: Failed to save data")
                return 1
        else:
            print(f"Error: Project '{name}' not found")
            return 1

    # Allocation Management Commands

    def allocate(self, staff_name: str, project_name: str, hours: float) -> int:
        """Allocate hours to a project for a staff member."""
        error = self.data.set_allocation(staff_name, project_name, hours)
        if error:
            print(f"Error: {error}")
            return 1

        if self.save():
            print(f"✓ Allocated {hours} hours: {staff_name} → {project_name}")

            # Check for over-allocation
            if self.data.is_over_allocated(staff_name):
                total = self.data.get_staff_total_hours(staff_name)
                capacity = self.data.staff[staff_name].capacity
                print(f"⚠ Warning: {staff_name} is over-allocated ({total}/{capacity} hours)")

            return 0
        else:
            print("Error: Failed to save data")
            return 1

    def deallocate(self, staff_name: str, project_name: str) -> int:
        """Remove an allocation."""
        if self.data.remove_allocation(staff_name, project_name):
            if self.save():
                print(f"✓ Removed allocation: {staff_name} → {project_name}")
                return 0
            else:
                print("Error: Failed to save data")
                return 1
        else:
            print(f"Error: No allocation found for {staff_name} → {project_name}")
            return 1

    # View Commands

    def view_person(self, staff_name: str) -> int:
        """View allocations for a specific staff member."""
        if staff_name not in self.data.staff:
            print(f"Error: Staff member '{staff_name}' not found")
            return 1

        staff = self.data.staff[staff_name]
        allocations = self.data.get_staff_allocations(staff_name)

        print(f"\nStaff Member: {staff_name}")
        print(f"Capacity: {staff.capacity} hours/week")
        print()

        if not allocations:
            print("No allocations found.")
            print()
            return 0

        print(f"{'Project':<30} {'Hours':<10}")
        print("-" * 40)

        for alloc in sorted(allocations, key=lambda a: a.project_name):
            print(f"{alloc.project_name:<30} {alloc.hours:<10.1f}")

        total = self.data.get_staff_total_hours(staff_name)
        available = staff.capacity - total

        print("-" * 40)
        print(f"{'Total Allocated:':<30} {total:<10.1f}")
        print(f"{'Available:':<30} {available:<10.1f}")

        if self.data.is_over_allocated(staff_name):
            print(f"\n⚠ Warning: Over-allocated by {-available:.1f} hours")

        print()
        return 0

    def view_project(self, project_name: str) -> int:
        """View allocations for a specific project."""
        if project_name not in self.data.projects:
            print(f"Error: Project '{project_name}' not found")
            return 1

        allocations = self.data.get_project_allocations(project_name)

        print(f"\nProject: {project_name}")
        print()

        if not allocations:
            print("No allocations found.")
            print()
            return 0

        print(f"{'Staff Member':<30} {'Hours':<10}")
        print("-" * 40)

        for alloc in sorted(allocations, key=lambda a: a.staff_name):
            print(f"{alloc.staff_name:<30} {alloc.hours:<10.1f}")

        total = self.data.get_project_total_hours(project_name)

        print("-" * 40)
        print(f"{'Total Hours:':<30} {total:<10.1f}")
        print()
        return 0

    # Report Commands

    def report(self) -> int:
        """Generate a full allocation report."""
        print("\n" + "=" * 80)
        print("STAFF ALLOCATION REPORT")
        print("=" * 80)

        if not self.data.staff and not self.data.projects:
            print("\nNo data available.")
            print()
            return 0

        # Staff Summary
        if self.data.staff:
            print("\nSTAFF SUMMARY")
            print("-" * 80)
            print(f"{'Staff Member':<25} {'Capacity':<12} {'Allocated':<12} {'Available':<12} {'Status':<10}")
            print("-" * 80)

            for name, staff in sorted(self.data.staff.items()):
                allocated = self.data.get_staff_total_hours(name)
                available = staff.capacity - allocated
                status = "OVER" if self.data.is_over_allocated(name) else "OK"

                print(f"{name:<25} {staff.capacity:<12.1f} {allocated:<12.1f} {available:<12.1f} {status:<10}")

        # Project Summary
        if self.data.projects:
            print("\nPROJECT SUMMARY")
            print("-" * 80)
            print(f"{'Project Name':<30} {'Total Hours':<15} {'Staff Count':<15}")
            print("-" * 80)

            for name, project in sorted(self.data.projects.items()):
                total_hours = self.data.get_project_total_hours(name)
                staff_count = len(self.data.get_project_allocations(name))

                print(f"{name:<30} {total_hours:<15.1f} {staff_count:<15}")

        # Over-allocation Warnings
        over_allocated = [name for name in self.data.staff if self.data.is_over_allocated(name)]
        if over_allocated:
            print("\n⚠ OVER-ALLOCATION WARNINGS")
            print("-" * 80)
            for name in over_allocated:
                total = self.data.get_staff_total_hours(name)
                capacity = self.data.staff[name].capacity
                over = total - capacity
                print(f"  {name}: {total:.1f}/{capacity:.1f} hours (over by {over:.1f})")

        print("\n" + "=" * 80)
        print()
        return 0

    def summary(self) -> int:
        """Show summary statistics."""
        total_staff = len(self.data.staff)
        total_projects = len(self.data.projects)
        total_allocations = len(self.data.allocations)
        over_allocated_count = sum(1 for name in self.data.staff if self.data.is_over_allocated(name))

        total_capacity = sum(staff.capacity for staff in self.data.staff.values())
        total_allocated = sum(alloc.hours for alloc in self.data.allocations)
        total_available = total_capacity - total_allocated

        print("\nSUMMARY STATISTICS")
        print("-" * 40)
        print(f"Total Staff:          {total_staff}")
        print(f"Total Projects:       {total_projects}")
        print(f"Total Allocations:    {total_allocations}")
        print(f"Over-allocated Staff: {over_allocated_count}")
        print()
        print(f"Total Capacity:       {total_capacity:.1f} hours/week")
        print(f"Total Allocated:      {total_allocated:.1f} hours/week")
        print(f"Total Available:      {total_available:.1f} hours/week")

        if total_capacity > 0:
            utilization = (total_allocated / total_capacity) * 100
            print(f"Utilization:          {utilization:.1f}%")

        print()
        return 0


def main():
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description='Staff Allocation & Resource Management Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Staff commands
    staff_parser = subparsers.add_parser('staff', help='Manage staff members')
    staff_subparsers = staff_parser.add_subparsers(dest='staff_command')

    staff_add_parser = staff_subparsers.add_parser('add', help='Add a staff member')
    staff_add_parser.add_argument('name', help='Staff member name')
    staff_add_parser.add_argument('--capacity', type=float, default=40.0,
                                   help='Weekly capacity in hours (default: 40)')

    staff_list_parser = staff_subparsers.add_parser('list', help='List all staff members')

    staff_remove_parser = staff_subparsers.add_parser('remove', help='Remove a staff member')
    staff_remove_parser.add_argument('name', help='Staff member name')

    # Project commands
    project_parser = subparsers.add_parser('project', help='Manage projects')
    project_subparsers = project_parser.add_subparsers(dest='project_command')

    project_add_parser = project_subparsers.add_parser('add', help='Add a project')
    project_add_parser.add_argument('name', help='Project name')

    project_list_parser = project_subparsers.add_parser('list', help='List all projects')

    project_remove_parser = project_subparsers.add_parser('remove', help='Remove a project')
    project_remove_parser.add_argument('name', help='Project name')

    # Allocation commands
    allocate_parser = subparsers.add_parser('allocate', help='Allocate hours to a project')
    allocate_parser.add_argument('staff_name', help='Staff member name')
    allocate_parser.add_argument('project_name', help='Project name')
    allocate_parser.add_argument('hours', type=float, help='Hours per week')

    deallocate_parser = subparsers.add_parser('deallocate', help='Remove an allocation')
    deallocate_parser.add_argument('staff_name', help='Staff member name')
    deallocate_parser.add_argument('project_name', help='Project name')

    # View commands
    view_parser = subparsers.add_parser('view', help='View allocations')
    view_subparsers = view_parser.add_subparsers(dest='view_type')

    view_person_parser = view_subparsers.add_parser('person', help='View allocations by person')
    view_person_parser.add_argument('name', help='Staff member name')

    view_project_parser = view_subparsers.add_parser('project', help='View allocations by project')
    view_project_parser.add_argument('name', help='Project name')

    # Report commands
    report_parser = subparsers.add_parser('report', help='Generate full allocation report')
    summary_parser = subparsers.add_parser('summary', help='Show summary statistics')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    tracker = StaffTracker()

    # Route to appropriate command
    if args.command == 'staff':
        if args.staff_command == 'add':
            return tracker.staff_add(args.name, args.capacity)
        elif args.staff_command == 'list':
            return tracker.staff_list()
        elif args.staff_command == 'remove':
            return tracker.staff_remove(args.name)
        else:
            staff_parser.print_help()
            return 1

    elif args.command == 'project':
        if args.project_command == 'add':
            return tracker.project_add(args.name)
        elif args.project_command == 'list':
            return tracker.project_list()
        elif args.project_command == 'remove':
            return tracker.project_remove(args.name)
        else:
            project_parser.print_help()
            return 1

    elif args.command == 'allocate':
        return tracker.allocate(args.staff_name, args.project_name, args.hours)

    elif args.command == 'deallocate':
        return tracker.deallocate(args.staff_name, args.project_name)

    elif args.command == 'view':
        if args.view_type == 'person':
            return tracker.view_person(args.name)
        elif args.view_type == 'project':
            return tracker.view_project(args.name)
        else:
            view_parser.print_help()
            return 1

    elif args.command == 'report':
        return tracker.report()

    elif args.command == 'summary':
        return tracker.summary()

    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())
