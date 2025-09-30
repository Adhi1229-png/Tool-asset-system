#!/usr/bin/env python3
"""
Sample data script for Tool Asset Monitoring System
This script populates the database with sample tool data for testing purposes.
"""

import pymysql
from database_config import MYSQL_CONFIG

def insert_sample_data():
    """Insert sample tool data into the database"""
    
    sample_tools = [
        {
            'tool_number': 'T001',
            'plant': 'Plant A',
            'line': 'Line 1',
            'stage': 'Assembly',
            'make': 'Bosch',
            'type': 'Impact Wrench',
            'model': 'GDS18V-21',
            'position': 'LH',
            'shut_off_status': 'Active',
            'application': 'Bolt tightening',
            'range_value': '50-200 Nm',
            'specified_torque': '150 Nm',
            'calibration_frequency': 'Monthly'
        },
        {
            'tool_number': 'T002',
            'plant': 'Plant A',
            'line': 'Line 1',
            'stage': 'Assembly',
            'make': 'DeWalt',
            'type': 'Drill',
            'model': 'DCD791D2',
            'position': 'RH',
            'shut_off_status': 'Active',
            'application': 'Hole drilling',
            'range_value': '0-13mm',
            'specified_torque': '65 Nm',
            'calibration_frequency': 'Quarterly'
        },
        {
            'tool_number': 'T003',
            'plant': 'Plant A',
            'line': 'Line 2',
            'stage': 'Quality Control',
            'make': 'Snap-on',
            'type': 'Torque Wrench',
            'model': 'QJR2100',
            'position': 'Center',
            'shut_off_status': 'Active',
            'application': 'Precision torque',
            'range_value': '10-100 Nm',
            'specified_torque': '50 Nm',
            'calibration_frequency': 'Monthly'
        },
        {
            'tool_number': 'T004',
            'plant': 'Plant B',
            'line': 'Line 3',
            'stage': 'Welding',
            'make': 'Miller',
            'type': 'Welding Gun',
            'model': 'MIG-200',
            'position': 'LH',
            'shut_off_status': 'Maintenance',
            'application': 'Metal welding',
            'range_value': '50-200A',
            'specified_torque': 'N/A',
            'calibration_frequency': 'Annually'
        },
        {
            'tool_number': 'T005',
            'plant': 'Plant B',
            'line': 'Line 3',
            'stage': 'Welding',
            'make': 'Lincoln',
            'type': 'Plasma Cutter',
            'model': 'CUT-40',
            'position': 'RH',
            'shut_off_status': 'Active',
            'application': 'Metal cutting',
            'range_value': '0-40A',
            'specified_torque': 'N/A',
            'calibration_frequency': 'Quarterly'
        },
        {
            'tool_number': 'T006',
            'plant': 'Plant A',
            'line': 'Line 1',
            'stage': 'Assembly',
            'make': 'Makita',
            'type': 'Grinder',
            'model': 'GA4530',
            'position': 'Center',
            'shut_off_status': 'Inactive',
            'application': 'Surface grinding',
            'range_value': '115mm disc',
            'specified_torque': 'N/A',
            'calibration_frequency': 'Monthly'
        },
        {
            'tool_number': 'T007',
            'plant': 'Plant C',
            'line': 'Line 4',
            'stage': 'Packaging',
            'make': 'Pneumatic',
            'type': 'Stapler',
            'model': 'PS-200',
            'position': 'LH',
            'shut_off_status': 'Active',
            'application': 'Box stapling',
            'range_value': '10-20mm',
            'specified_torque': 'N/A',
            'calibration_frequency': 'Quarterly'
        },
        {
            'tool_number': 'T008',
            'plant': 'Plant C',
            'line': 'Line 4',
            'stage': 'Packaging',
            'make': 'Bosch',
            'type': 'Screwdriver',
            'model': 'GSR120-LI',
            'position': 'RH',
            'shut_off_status': 'Active',
            'application': 'Screw driving',
            'range_value': 'M3-M8',
            'specified_torque': '25 Nm',
            'calibration_frequency': 'Monthly'
        },
        {
            'tool_number': 'T009',
            'plant': 'Plant A',
            'line': 'Line 2',
            'stage': 'Quality Control',
            'make': 'Mitutoyo',
            'type': 'Calipers',
            'model': 'CD-15CX',
            'position': 'Center',
            'shut_off_status': 'Active',
            'application': 'Precision measurement',
            'range_value': '0-150mm',
            'specified_torque': 'N/A',
            'calibration_frequency': 'Annually'
        },
        {
            'tool_number': 'T010',
            'plant': 'Plant B',
            'line': 'Line 3',
            'stage': 'Welding',
            'make': 'ESAB',
            'type': 'Welding Helmet',
            'model': 'A50',
            'position': 'Center',
            'shut_off_status': 'Active',
            'application': 'Eye protection',
            'range_value': 'Shade 8-13',
            'specified_torque': 'N/A',
            'calibration_frequency': 'Quarterly'
        }
    ]
    
    try:
        # Connect to database
        conn = pymysql.connect(**MYSQL_CONFIG)
        cursor = conn.cursor()
        
        # Use the database
        cursor.execute(f"USE {MYSQL_CONFIG['database']}")
        
        # Insert sample data
        for tool in sample_tools:
            try:
                cursor.execute('''
                    INSERT INTO tools (tool_number, plant, line, stage, make, type, model, 
                                     position, shut_off_status, application, range_value, 
                                     specified_torque, calibration_frequency)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ''', (
                    tool['tool_number'], tool['plant'], tool['line'], tool['stage'],
                    tool['make'], tool['type'], tool['model'], tool['position'],
                    tool['shut_off_status'], tool['application'], tool['range_value'],
                    tool['specified_torque'], tool['calibration_frequency']
                ))
                print(f"✓ Inserted tool: {tool['tool_number']}")
            except pymysql.IntegrityError:
                print(f"⚠ Tool {tool['tool_number']} already exists, skipping...")
        
        conn.commit()
        print(f"\n✅ Successfully inserted {len(sample_tools)} sample tools!")
        
    except Exception as e:
        print(f"❌ Error inserting sample data: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

def clear_sample_data():
    """Clear all sample data from the database"""
    try:
        conn = pymysql.connect(**MYSQL_CONFIG)
        cursor = conn.cursor()
        cursor.execute(f"USE {MYSQL_CONFIG['database']}")
        cursor.execute("DELETE FROM tools")
        conn.commit()
        print("✅ All sample data cleared!")
    except Exception as e:
        print(f"❌ Error clearing data: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == '__main__':
    print("Tool Asset Monitoring System - Sample Data Manager")
    print("=" * 50)
    
    while True:
        print("\nOptions:")
        print("1. Insert sample data")
        print("2. Clear all data")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            insert_sample_data()
        elif choice == '2':
            confirm = input("Are you sure you want to clear all data? (y/N): ").strip().lower()
            if confirm == 'y':
                clear_sample_data()
            else:
                print("Operation cancelled.")
        elif choice == '3':
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")
