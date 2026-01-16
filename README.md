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

# Install dependencies (required for web UI)
pip install -r requirements.txt
```

## Usage Options

This tool provides two interfaces:
1. **Command-Line Interface (CLI)** - for terminal usage
2. **Web Interface** - for browser-based access

## Quick Start

### Web Interface (Recommended)

```bash
# Start the web server
python web_app.py

# Open your browser to:
# http://localhost:5000
```

The web interface provides:
- Dashboard with summary statistics and visualizations
- Interactive forms for managing staff, projects, and allocations
- Real-time updates and warnings for over-allocation
- Responsive design for mobile and desktop

### Command-Line Interface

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

## CLI Usage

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

## Web API

The web interface exposes a REST API that can be used for integration with other tools:

### Endpoints

**Staff Management**
- `GET /api/staff` - List all staff members
- `POST /api/staff` - Add a staff member
- `DELETE /api/staff/<name>` - Remove a staff member
- `GET /api/staff/<name>/allocations` - Get allocations for a staff member

**Project Management**
- `GET /api/projects` - List all projects
- `POST /api/projects` - Add a project
- `DELETE /api/projects/<name>` - Remove a project
- `GET /api/projects/<name>/allocations` - Get allocations for a project

**Allocation Management**
- `GET /api/allocations` - List all allocations
- `POST /api/allocations` - Create/update an allocation
- `DELETE /api/allocations` - Remove an allocation

**Reports**
- `GET /api/summary` - Get summary statistics

### Example API Usage

```bash
# Add a staff member
curl -X POST http://localhost:5000/api/staff \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "capacity": 40}'

# Create an allocation
curl -X POST http://localhost:5000/api/allocations \
  -H "Content-Type: application/json" \
  -d '{"staff_name": "John Doe", "project_name": "Project A", "hours": 20}'

# Get summary
curl http://localhost:5000/api/summary
```

## Data Storage

Data is stored in `allocations.json` in the current directory. This file is automatically created and updated as you use the tool. Both the CLI and web interface share the same data file.

## License

MIT License
