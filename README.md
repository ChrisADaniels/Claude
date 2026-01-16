# Staff Allocation & Resource Management Tool

A command-line tool for tracking staff allocation and managing resources across projects. Track weekly hours by person and project to optimize resource utilization.

## Features

- **Staff Management**: Add, remove, and list staff members with their weekly capacity
- **Project Management**: Create and manage projects
- **Resource Allocation**: Assign staff to projects with specific weekly hours
- **Over-allocation Detection**: Automatically warns when staff are allocated beyond capacity
- **Multiple Views**: View allocations by person or by project
- **Reports**: Generate summary reports showing resource utilization

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd Claude

# Install dependencies
pip install -r requirements.txt
```

## Quick Start

```bash
# Add staff members
python staff_tracker.py staff add "John Doe" --capacity 40
python staff_tracker.py staff add "Jane Smith" --capacity 35

# Add projects
python staff_tracker.py project add "Website Redesign"
python staff_tracker.py project add "Mobile App"

# Allocate hours
python staff_tracker.py allocate "John Doe" "Website Redesign" 20
python staff_tracker.py allocate "John Doe" "Mobile App" 15

# View allocations
python staff_tracker.py view person "John Doe"
python staff_tracker.py view project "Website Redesign"
python staff_tracker.py report
```

## Usage

### Staff Management

```bash
# Add a staff member (default capacity: 40 hours/week)
python staff_tracker.py staff add "Name" [--capacity HOURS]

# List all staff
python staff_tracker.py staff list

# Remove a staff member
python staff_tracker.py staff remove "Name"
```

### Project Management

```bash
# Add a project
python staff_tracker.py project add "Project Name"

# List all projects
python staff_tracker.py project list

# Remove a project
python staff_tracker.py project remove "Project Name"
```

### Allocation Management

```bash
# Allocate hours to a project
python staff_tracker.py allocate "Staff Name" "Project Name" HOURS

# Update allocation
python staff_tracker.py allocate "Staff Name" "Project Name" HOURS

# Remove allocation
python staff_tracker.py deallocate "Staff Name" "Project Name"
```

### Viewing & Reports

```bash
# View allocations by person
python staff_tracker.py view person "Staff Name"

# View allocations by project
python staff_tracker.py view project "Project Name"

# Generate full allocation report
python staff_tracker.py report

# Show summary statistics
python staff_tracker.py summary
```

## Data Storage

Data is stored in `allocations.json` in the current directory. This file is automatically created and updated as you use the tool.

## License

MIT License
