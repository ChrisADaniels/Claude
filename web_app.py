#!/usr/bin/env python3
"""
Web interface for Staff Allocation & Resource Management Tool
Flask-based web application providing REST API and web UI.
"""

from flask import Flask, jsonify, request, render_template, send_from_directory
from staff_tracker import StaffTracker
import os

app = Flask(__name__, static_folder='static', template_folder='templates')
tracker = StaffTracker()


# API Endpoints

@app.route('/api/staff', methods=['GET'])
def get_staff():
    """Get all staff members with their allocations."""
    staff_list = []
    for name, staff in tracker.data.staff.items():
        allocated = tracker.data.get_staff_total_hours(name)
        available = staff.capacity - allocated
        is_over = tracker.data.is_over_allocated(name)

        staff_list.append({
            'name': name,
            'capacity': staff.capacity,
            'allocated': allocated,
            'available': available,
            'status': 'over' if is_over else 'ok',
            'created_at': staff.created_at
        })

    return jsonify({'staff': sorted(staff_list, key=lambda x: x['name'])})


@app.route('/api/staff', methods=['POST'])
def add_staff():
    """Add a new staff member."""
    data = request.json
    name = data.get('name', '').strip()
    capacity = float(data.get('capacity', 40.0))

    if not name:
        return jsonify({'error': 'Name is required'}), 400

    if capacity <= 0:
        return jsonify({'error': 'Capacity must be positive'}), 400

    if tracker.data.add_staff(name, capacity):
        if tracker.save():
            return jsonify({'message': f'Added staff member: {name}', 'name': name}), 201
        else:
            return jsonify({'error': 'Failed to save data'}), 500
    else:
        return jsonify({'error': f'Staff member "{name}" already exists'}), 400


@app.route('/api/staff/<name>', methods=['DELETE'])
def delete_staff(name):
    """Remove a staff member."""
    if tracker.data.remove_staff(name):
        if tracker.save():
            return jsonify({'message': f'Removed staff member: {name}'}), 200
        else:
            return jsonify({'error': 'Failed to save data'}), 500
    else:
        return jsonify({'error': f'Staff member "{name}" not found'}), 404


@app.route('/api/projects', methods=['GET'])
def get_projects():
    """Get all projects with their allocations."""
    project_list = []
    for name, project in tracker.data.projects.items():
        total_hours = tracker.data.get_project_total_hours(name)
        staff_count = len(tracker.data.get_project_allocations(name))

        project_list.append({
            'name': name,
            'total_hours': total_hours,
            'staff_count': staff_count,
            'created_at': project.created_at
        })

    return jsonify({'projects': sorted(project_list, key=lambda x: x['name'])})


@app.route('/api/projects', methods=['POST'])
def add_project():
    """Add a new project."""
    data = request.json
    name = data.get('name', '').strip()

    if not name:
        return jsonify({'error': 'Name is required'}), 400

    if tracker.data.add_project(name):
        if tracker.save():
            return jsonify({'message': f'Added project: {name}', 'name': name}), 201
        else:
            return jsonify({'error': 'Failed to save data'}), 500
    else:
        return jsonify({'error': f'Project "{name}" already exists'}), 400


@app.route('/api/projects/<name>', methods=['DELETE'])
def delete_project(name):
    """Remove a project."""
    if tracker.data.remove_project(name):
        if tracker.save():
            return jsonify({'message': f'Removed project: {name}'}), 200
        else:
            return jsonify({'error': 'Failed to save data'}), 500
    else:
        return jsonify({'error': f'Project "{name}" not found'}), 404


@app.route('/api/allocations', methods=['GET'])
def get_allocations():
    """Get all allocations."""
    allocations = []
    for alloc in tracker.data.allocations:
        allocations.append({
            'staff_name': alloc.staff_name,
            'project_name': alloc.project_name,
            'hours': alloc.hours,
            'created_at': alloc.created_at,
            'updated_at': alloc.updated_at
        })

    return jsonify({'allocations': allocations})


@app.route('/api/allocations', methods=['POST'])
def create_allocation():
    """Create or update an allocation."""
    data = request.json
    staff_name = data.get('staff_name', '').strip()
    project_name = data.get('project_name', '').strip()
    hours = float(data.get('hours', 0))

    if not staff_name or not project_name:
        return jsonify({'error': 'Staff name and project name are required'}), 400

    error = tracker.data.set_allocation(staff_name, project_name, hours)
    if error:
        return jsonify({'error': error}), 400

    if tracker.save():
        warning = None
        if tracker.data.is_over_allocated(staff_name):
            total = tracker.data.get_staff_total_hours(staff_name)
            capacity = tracker.data.staff[staff_name].capacity
            warning = f'{staff_name} is over-allocated ({total}/{capacity} hours)'

        return jsonify({
            'message': f'Allocated {hours} hours: {staff_name} → {project_name}',
            'warning': warning
        }), 200
    else:
        return jsonify({'error': 'Failed to save data'}), 500


@app.route('/api/allocations', methods=['DELETE'])
def delete_allocation():
    """Remove an allocation."""
    data = request.json
    staff_name = data.get('staff_name', '').strip()
    project_name = data.get('project_name', '').strip()

    if not staff_name or not project_name:
        return jsonify({'error': 'Staff name and project name are required'}), 400

    if tracker.data.remove_allocation(staff_name, project_name):
        if tracker.save():
            return jsonify({'message': f'Removed allocation: {staff_name} → {project_name}'}), 200
        else:
            return jsonify({'error': 'Failed to save data'}), 500
    else:
        return jsonify({'error': f'No allocation found for {staff_name} → {project_name}'}), 404


@app.route('/api/staff/<name>/allocations', methods=['GET'])
def get_staff_allocations(name):
    """Get allocations for a specific staff member."""
    if name not in tracker.data.staff:
        return jsonify({'error': f'Staff member "{name}" not found'}), 404

    staff = tracker.data.staff[name]
    allocations = tracker.data.get_staff_allocations(name)

    alloc_list = [
        {
            'project_name': a.project_name,
            'hours': a.hours,
            'updated_at': a.updated_at
        }
        for a in sorted(allocations, key=lambda x: x.project_name)
    ]

    total = tracker.data.get_staff_total_hours(name)
    available = staff.capacity - total

    return jsonify({
        'staff_name': name,
        'capacity': staff.capacity,
        'allocations': alloc_list,
        'total_allocated': total,
        'available': available,
        'is_over_allocated': tracker.data.is_over_allocated(name)
    })


@app.route('/api/projects/<name>/allocations', methods=['GET'])
def get_project_allocations(name):
    """Get allocations for a specific project."""
    if name not in tracker.data.projects:
        return jsonify({'error': f'Project "{name}" not found'}), 404

    allocations = tracker.data.get_project_allocations(name)

    alloc_list = [
        {
            'staff_name': a.staff_name,
            'hours': a.hours,
            'updated_at': a.updated_at
        }
        for a in sorted(allocations, key=lambda x: x.staff_name)
    ]

    total = tracker.data.get_project_total_hours(name)

    return jsonify({
        'project_name': name,
        'allocations': alloc_list,
        'total_hours': total
    })


@app.route('/api/summary', methods=['GET'])
def get_summary():
    """Get summary statistics."""
    total_staff = len(tracker.data.staff)
    total_projects = len(tracker.data.projects)
    total_allocations = len(tracker.data.allocations)
    over_allocated_count = sum(1 for name in tracker.data.staff if tracker.data.is_over_allocated(name))

    total_capacity = sum(staff.capacity for staff in tracker.data.staff.values())
    total_allocated = sum(alloc.hours for alloc in tracker.data.allocations)
    total_available = total_capacity - total_allocated

    utilization = (total_allocated / total_capacity * 100) if total_capacity > 0 else 0

    return jsonify({
        'total_staff': total_staff,
        'total_projects': total_projects,
        'total_allocations': total_allocations,
        'over_allocated_count': over_allocated_count,
        'total_capacity': total_capacity,
        'total_allocated': total_allocated,
        'total_available': total_available,
        'utilization': utilization
    })


# Web UI Routes

@app.route('/')
def index():
    """Serve the main web UI."""
    return render_template('index.html')


@app.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'}), 200


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)

    print("Starting Staff Allocation Web UI...")
    print("Access the application at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
