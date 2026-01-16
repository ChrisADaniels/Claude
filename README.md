# Staff Allocation & Resource Management Tool

A command-line tool for tracking staff allocation and managing resources across projects. Track weekly hours by person and project to optimize resource utilization.

## Features

- **Staff Management**: Add, remove, and list staff members with their weekly capacity
- **Project Management**: Create and manage projects
- **Resource Allocation**: Assign staff to projects with specific weekly hours
- **Over-allocation Detection**: Automatically warns when staff are allocated beyond capacity
- **Multiple Views**: View allocations by person or by project
- **Reports**: Generate summary reports showing resource utilization

## Prerequisites

Before installing, make sure you have:

- **Python 3.7 or higher** installed on your computer
  - Check your Python version: `python --version` or `python3 --version`
  - Download Python from: https://www.python.org/downloads/
- **pip** (Python package installer)
  - Usually comes with Python
  - Check if installed: `pip --version` or `pip3 --version`
- **Git** (to clone the repository)
  - Download from: https://git-scm.com/downloads

## Installation & Setup

Follow these steps to set up the tool on your computer:

### Step 1: Download the Code

Open a terminal (Command Prompt on Windows, Terminal on Mac/Linux) and run:

```bash
# Clone the repository to your computer
git clone https://github.com/ChrisADaniels/Claude.git

# Navigate into the project folder
cd Claude
```

After this, you'll be inside the `Claude` directory where all the tool files are located.

### Step 2: Install Dependencies (For Web UI)

If you want to use the web interface, you need to install Flask:

```bash
# Install Flask and other dependencies
pip install -r requirements.txt
```

**Note**: If you get a "pip: command not found" error, try using `pip3` instead:
```bash
pip3 install -r requirements.txt
```

**For CLI-only usage**: If you only want to use the command-line tool (no web interface), you can skip this step since the CLI uses only Python's standard library.

### Step 3: Verify Installation

Check that everything is set up correctly:

```bash
# Test the CLI tool
python staff_tracker.py --help

# You should see the help menu with available commands
```

## Usage Options

This tool provides two interfaces:
1. **Command-Line Interface (CLI)** - for terminal usage
2. **Web Interface** - for browser-based access

## Quick Start

Once installed, make sure you're in the `Claude` directory before running any commands:

```bash
cd Claude  # Make sure you're in the project directory
```

### Web Interface (Recommended)

Start the web server from the `Claude` directory:

```bash
# Start the web server
python web_app.py

# You should see:
# "Starting Staff Allocation Web UI..."
# "Access the application at: http://localhost:5000"
```

Then open your web browser and go to: **http://localhost:5000**

The web interface provides:
- Dashboard with summary statistics and visualizations
- Interactive forms for managing staff, projects, and allocations
- Real-time updates and warnings for over-allocation
- Responsive design for mobile and desktop

**To stop the server**: Press `Ctrl+C` in the terminal

### Command-Line Interface

Use the CLI from the `Claude` directory:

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

## Troubleshooting

### Common Issues

**"python: command not found"**
- Try using `python3` instead of `python`:
  ```bash
  python3 web_app.py
  python3 staff_tracker.py --help
  ```

**"pip: command not found"**
- Try using `pip3` instead of `pip`:
  ```bash
  pip3 install -r requirements.txt
  ```

**"No module named 'flask'"**
- You need to install Flask first:
  ```bash
  pip install -r requirements.txt
  ```
- Make sure you're in the `Claude` directory when running this command

**"Address already in use" when starting web server**
- Port 5000 is already being used by another application
- Either stop the other application or change the port in `web_app.py` (last line: `app.run(... port=5000)`)

**Web page doesn't load**
- Make sure the web server is running (you should see "Running on http://0.0.0.0:5000")
- Try accessing http://127.0.0.1:5000 instead of http://localhost:5000
- Check if your firewall is blocking the connection

**"Can't find allocations.json"**
- This file is created automatically when you first add data
- Make sure you're running commands from the `Claude` directory
- The file will be created in whichever directory you run the commands from

### Need More Help?

If you encounter other issues:
1. Make sure you're using Python 3.7 or higher: `python --version`
2. Make sure you're in the `Claude` directory: `pwd` (Mac/Linux) or `cd` (Windows)
3. Try reinstalling dependencies: `pip install -r requirements.txt --force-reinstall`

## License

MIT License
