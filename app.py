from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import pymysql
import qrcode
import io
import base64
import json
from datetime import datetime
import os
import pandas as pd
from werkzeug.utils import secure_filename
from database_config import DB_CONFIG, DB_TYPE, SECRET_KEY, DEBUG

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = SECRET_KEY

# Configure file upload settings
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'csv'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Create uploads directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def init_db():
    """Initialize the database with tool assets table"""
    try:
        if DB_TYPE == 'postgresql':
            # PostgreSQL connection
            conn = psycopg2.connect(**DB_CONFIG)
            cursor = conn.cursor()
        else:
            # MySQL connection
            # First connect without specifying database to create it
            config_without_db = DB_CONFIG.copy()
            del config_without_db['database']
            
            conn = pymysql.connect(**config_without_db)
            cursor = conn.cursor()
            
            # Create database if it doesn't exist
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
            conn.commit()
            conn.close()
            
            # Now connect to the specific database
            conn = pymysql.connect(**DB_CONFIG)
            cursor = conn.cursor()
        
        if DB_TYPE == 'postgresql':
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tools (
                    id SERIAL PRIMARY KEY,
                    tool_number VARCHAR(50) UNIQUE NOT NULL,
                    plant VARCHAR(100),
                    line VARCHAR(100),
                    stage VARCHAR(100),
                    make VARCHAR(100),
                    type VARCHAR(100),
                    model VARCHAR(100),
                    position VARCHAR(50),
                    shut_off_status VARCHAR(50),
                    application VARCHAR(200),
                    range_value VARCHAR(100),
                    specified_torque VARCHAR(100),
                    calibration_frequency VARCHAR(100),
                    serial_number VARCHAR(100),
                    purchase_date DATE,
                    warranty_expiry DATE,
                    last_calibration_date DATE,
                    next_calibration_date DATE,
                    responsible_person VARCHAR(100),
                    cost DECIMAL(10,2),
                    supplier VARCHAR(100),
                    custom_field VARCHAR(500),
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
        else:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tools (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    tool_number VARCHAR(50) UNIQUE NOT NULL,
                    plant VARCHAR(100),
                    line VARCHAR(100),
                    stage VARCHAR(100),
                    make VARCHAR(100),
                    type VARCHAR(100),
                    model VARCHAR(100),
                    position VARCHAR(50),
                    shut_off_status VARCHAR(50),
                    application VARCHAR(200),
                    range_value VARCHAR(100),
                    specified_torque VARCHAR(100),
                    calibration_frequency VARCHAR(100),
                    serial_number VARCHAR(100),
                    purchase_date DATE,
                    warranty_expiry DATE,
                    last_calibration_date DATE,
                    next_calibration_date DATE,
                    responsible_person VARCHAR(100),
                    cost DECIMAL(10,2),
                    supplier VARCHAR(100),
                    custom_field VARCHAR(500),
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            ''')
        
        conn.commit()
        print("Database initialized successfully!")
        
        # Add new columns to existing table if they don't exist
        add_new_columns(cursor)
        conn.commit()
        
    except Exception as e:
        print(f"Error initializing database: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

def add_new_columns(cursor):
    """Add new columns to existing tools table"""
    new_columns = [
        ('serial_number', 'VARCHAR(100)'),
        ('purchase_date', 'DATE'),
        ('warranty_expiry', 'DATE'),
        ('last_calibration_date', 'DATE'),
        ('next_calibration_date', 'DATE'),
        ('responsible_person', 'VARCHAR(100)'),
        ('cost', 'DECIMAL(10,2)'),
        ('supplier', 'VARCHAR(100)'),
        ('custom_field', 'VARCHAR(500)'),
        ('notes', 'TEXT')
    ]
    
    # Remove old columns if they exist
    old_columns = ['location', 'department']
    for column_name in old_columns:
        try:
            cursor.execute(f"ALTER TABLE tools DROP COLUMN {column_name}")
            print(f"Removed column: {column_name}")
        except Exception as e:
            # Column might not exist, ignore error
            if "doesn't exist" not in str(e):
                print(f"Error removing column {column_name}: {e}")
    
    # Add new columns
    for column_name, column_type in new_columns:
        try:
            cursor.execute(f"ALTER TABLE tools ADD COLUMN {column_name} {column_type}")
            print(f"Added column: {column_name}")
        except Exception as e:
            # Column might already exist, ignore error
            if "Duplicate column name" not in str(e):
                print(f"Error adding column {column_name}: {e}")

def get_db_connection():
    """Get database connection"""
    if DB_TYPE == 'postgresql':
        conn = psycopg2.connect(**DB_CONFIG)
    else:
        conn = pymysql.connect(**DB_CONFIG)
    return conn

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def import_tools_from_excel(file_path):
    """Import tools from Excel file"""
    try:
        # Read Excel file
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)
        
        # Check if the first row contains the actual headers
        if df.iloc[0, 0] == 'S.NO' or 'TOOL' in str(df.iloc[0, 0]):
            # Use first row as headers and skip it from data
            df.columns = df.iloc[0]
            df = df.drop(df.index[0]).reset_index(drop=True)
        
        # Clean column names (remove spaces, convert to lowercase)
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_').str.replace('/', '_')
        
        # Expected column mappings (after cleaning)
        column_mappings = {
            'tool_number': ['tool_number', 'tool_no', 'tool_id', 'id', 's_no'],
            'plant': ['plant', 'facility', 'location'],
            'line': ['line', 'production_line', 'line_no'],
            'stage': ['stage', 'process_stage', 'operation'],
            'make': ['make', 'manufacturer', 'brand', 'tool_make'],
            'type': ['type', 'tool_type', 'category', 'tool_type'],
            'model': ['model', 'model_no', 'model_number', 'tool_model'],
            'position': ['position', 'pos', 'location_position', 'lh_rh_center'],
            'shut_off_status': ['shut_off_status', 'status', 'tool_status', 'shut_off_non_shut_off'],
            'application': ['application', 'use', 'purpose'],
            'range_value': ['range_value', 'range', 'specification', 'tool_range'],
            'specified_torque': ['specified_torque', 'torque', 'torque_value', 'specification_torque'],
            'calibration_frequency': ['calibration_frequency', 'calibration', 'frequency', 'calibration_frequency_']
        }
        
        # Map columns
        mapped_df = pd.DataFrame()
        for target_col, possible_cols in column_mappings.items():
            for col in possible_cols:
                if col in df.columns:
                    mapped_df[target_col] = df[col]
                    break
            if target_col not in mapped_df.columns:
                mapped_df[target_col] = None
        
        # Clean data
        mapped_df = mapped_df.fillna('')
        mapped_df = mapped_df.astype(str)
        
        # Import to database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        imported_count = 0
        skipped_count = 0
        errors = []
        
        for index, row in mapped_df.iterrows():
            try:
                # Skip if tool_number is empty
                if not row['tool_number'] or row['tool_number'].strip() == '':
                    skipped_count += 1
                    continue
                
                cursor.execute('''
                    INSERT INTO tools (tool_number, plant, line, stage, make, type, model, 
                                     position, shut_off_status, application, range_value, 
                                     specified_torque, calibration_frequency)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                    plant = VALUES(plant),
                    line = VALUES(line),
                    stage = VALUES(stage),
                    make = VALUES(make),
                    type = VALUES(type),
                    model = VALUES(model),
                    position = VALUES(position),
                    shut_off_status = VALUES(shut_off_status),
                    application = VALUES(application),
                    range_value = VALUES(range_value),
                    specified_torque = VALUES(specified_torque),
                    calibration_frequency = VALUES(calibration_frequency),
                    updated_at = CURRENT_TIMESTAMP
                ''', (
                    row['tool_number'].strip(),
                    row['plant'].strip() if row['plant'] else None,
                    row['line'].strip() if row['line'] else None,
                    row['stage'].strip() if row['stage'] else None,
                    row['make'].strip() if row['make'] else None,
                    row['type'].strip() if row['type'] else None,
                    row['model'].strip() if row['model'] else None,
                    row['position'].strip() if row['position'] else None,
                    row['shut_off_status'].strip() if row['shut_off_status'] else None,
                    row['application'].strip() if row['application'] else None,
                    row['range_value'].strip() if row['range_value'] else None,
                    row['specified_torque'].strip() if row['specified_torque'] else None,
                    row['calibration_frequency'].strip() if row['calibration_frequency'] else None
                ))
                imported_count += 1
                
            except Exception as e:
                errors.append(f"Row {index + 2}: {str(e)}")
                skipped_count += 1
        
        conn.commit()
        conn.close()
        
        return {
            'success': True,
            'imported_count': imported_count,
            'skipped_count': skipped_count,
            'errors': errors
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

@app.route('/')
def index():
    """Main page for tool management"""
    return render_template('index.html')

@app.route('/scan')
def scan_page():
    """QR code scanning page"""
    return render_template('scan.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload and import Excel file"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Import tools from Excel
        result = import_tools_from_excel(file_path)
        
        # Clean up uploaded file
        try:
            os.remove(file_path)
        except:
            pass
        
        if result['success']:
            return jsonify({
                'message': 'File imported successfully',
                'imported_count': result['imported_count'],
                'skipped_count': result['skipped_count'],
                'errors': result['errors']
            })
        else:
            return jsonify({'error': result['error']}), 400
    
    return jsonify({'error': 'Invalid file type. Please upload Excel (.xlsx, .xls) or CSV files only.'}), 400

@app.route('/api/template', methods=['GET'])
def download_template():
    """Download Excel template for tool data"""
    try:
        # Create template DataFrame
        template_data = {
            'Tool Number': ['T001', 'T002', 'T003'],
            'Plant': ['Plant A', 'Plant A', 'Plant B'],
            'Line': ['Line 1', 'Line 1', 'Line 2'],
            'Stage': ['Assembly', 'Assembly', 'Quality Control'],
            'Make': ['Bosch', 'DeWalt', 'Snap-on'],
            'Type': ['Impact Wrench', 'Drill', 'Torque Wrench'],
            'Model': ['GDS18V-21', 'DCD791D2', 'QJR2100'],
            'Position': ['LH', 'RH', 'Center'],
            'Shut-Off Status': ['Active', 'Active', 'Active'],
            'Application': ['Bolt tightening', 'Hole drilling', 'Precision torque'],
            'Range': ['50-200 Nm', '0-13mm', '10-100 Nm'],
            'Specified Torque': ['150 Nm', '65 Nm', '50 Nm'],
            'Calibration Frequency': ['Monthly', 'Quarterly', 'Monthly']
        }
        
        df = pd.DataFrame(template_data)
        
        # Create Excel file in memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Tool Data', index=False)
            
            # Add instructions sheet
            instructions = pd.DataFrame({
                'Column': ['Tool Number', 'Plant', 'Line', 'Stage', 'Make', 'Type', 'Model', 'Position', 'Shut-Off Status', 'Application', 'Range', 'Specified Torque', 'Calibration Frequency'],
                'Description': [
                    'Unique identifier for the tool (REQUIRED)',
                    'Manufacturing plant or facility name',
                    'Production line identifier',
                    'Manufacturing stage or process',
                    'Tool manufacturer or brand',
                    'Type or category of tool',
                    'Specific model number',
                    'Position: LH (Left Hand), RH (Right Hand), or Center',
                    'Status: Active, Inactive, or Maintenance',
                    'Intended use or application',
                    'Operating range or specification',
                    'Required torque setting',
                    'How often tool needs calibration'
                ],
                'Example': [
                    'T001',
                    'Plant A',
                    'Line 1',
                    'Assembly',
                    'Bosch',
                    'Impact Wrench',
                    'GDS18V-21',
                    'LH',
                    'Active',
                    'Bolt tightening',
                    '50-200 Nm',
                    '150 Nm',
                    'Monthly'
                ]
            })
            instructions.to_excel(writer, sheet_name='Instructions', index=False)
        
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name='tool_data_template.xlsx'
        )
        
    except Exception as e:
        return jsonify({'error': f'Error creating template: {str(e)}'}), 500

@app.route('/api/tools', methods=['GET'])
def get_tools():
    """Get all tools"""
    conn = get_db_connection()
    if DB_TYPE == 'postgresql':
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tools ORDER BY tool_number')
        columns = [desc[0] for desc in cursor.description]
        tools = [dict(zip(columns, row)) for row in cursor.fetchall()]
    else:
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute('SELECT * FROM tools ORDER BY tool_number')
        tools = cursor.fetchall()
    conn.close()
    
    return jsonify(tools)

@app.route('/api/tools/<tool_number>', methods=['GET'])
def get_tool(tool_number):
    """Get specific tool by tool number"""
    conn = get_db_connection()
    if DB_TYPE == 'postgresql':
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tools WHERE tool_number = %s', (tool_number,))
        columns = [desc[0] for desc in cursor.description]
        result = cursor.fetchone()
        tool = dict(zip(columns, result)) if result else None
    else:
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute('SELECT * FROM tools WHERE tool_number = %s', (tool_number,))
        tool = cursor.fetchone()
    conn.close()
    
    if tool is None:
        return jsonify({'error': 'Tool not found'}), 404
    
    return jsonify(tool)

@app.route('/api/tools', methods=['POST'])
def create_tool():
    """Create a new tool"""
    data = request.get_json()
    
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO tools (tool_number, plant, line, stage, make, type, model, 
                             position, shut_off_status, application, range_value, 
                             specified_torque, calibration_frequency, serial_number,
                             purchase_date, warranty_expiry, last_calibration_date,
                             next_calibration_date, responsible_person, cost, supplier, 
                             custom_field, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (
            data['tool_number'], data.get('plant'), data.get('line'), data.get('stage'),
            data.get('make'), data.get('type'), data.get('model'), data.get('position'),
            data.get('shut_off_status'), data.get('application'), data.get('range_value'),
            data.get('specified_torque'), data.get('calibration_frequency'), data.get('serial_number'),
            data.get('purchase_date') or None, data.get('warranty_expiry') or None, data.get('last_calibration_date') or None,
            data.get('next_calibration_date') or None, data.get('responsible_person'), 
            data.get('cost') or None, data.get('supplier'), data.get('custom_field'), data.get('notes')
        ))
        conn.commit()
        tool_id = cursor.lastrowid
    except (pymysql.IntegrityError, psycopg2.IntegrityError):
        return jsonify({'error': 'Tool number already exists'}), 400
    except Exception as e:
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    finally:
        conn.close()
    
    return jsonify({'id': tool_id, 'message': 'Tool created successfully'}), 201


@app.route('/api/tools/<tool_number>', methods=['DELETE'])
def delete_tool(tool_number):
    """Delete a tool"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM tools WHERE tool_number = %s', (tool_number,))
    
    if cursor.rowcount == 0:
        conn.close()
        return jsonify({'error': 'Tool not found'}), 404
    
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Tool deleted successfully'})

@app.route('/api/tools/<tool_number>/qr', methods=['GET'])
def generate_qr_code(tool_number):
    """Generate QR code for a tool"""
    conn = get_db_connection()
    if DB_TYPE == 'postgresql':
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tools WHERE tool_number = %s', (tool_number,))
        columns = [desc[0] for desc in cursor.description]
        result = cursor.fetchone()
        tool = dict(zip(columns, result)) if result else None
    else:
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute('SELECT * FROM tools WHERE tool_number = %s', (tool_number,))
        tool = cursor.fetchone()
    conn.close()
    
    if tool is None:
        return jsonify({'error': 'Tool not found'}), 404
    
    # Create QR code data
    qr_data = {
        'tool_number': tool['tool_number'],
        'plant': tool['plant'],
        'line': tool['line'],
        'stage': tool['stage'],
        'make': tool['make'],
        'type': tool['type'],
        'model': tool['model'],
        'position': tool['position'],
        'shut_off_status': tool['shut_off_status'],
        'application': tool['application'],
        'range_value': tool['range_value'],
        'specified_torque': tool['specified_torque'],
        'calibration_frequency': tool['calibration_frequency'],
        'last_updated': str(tool['updated_at']) if tool['updated_at'] else None
    }
    
    # Generate QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(json.dumps(qr_data))
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
    
    return jsonify({
        'qr_code': f'data:image/png;base64,{img_base64}',
        'tool_number': tool_number,
        'tool_data': tool
    })

@app.route('/api/scan', methods=['POST'])
def scan_qr_code():
    """Process scanned QR code data"""
    data = request.get_json()
    qr_data = data.get('qr_data')
    
    if not qr_data:
        return jsonify({'error': 'No QR data provided'}), 400
    
    try:
        # Parse QR code data
        tool_info = json.loads(qr_data)
        tool_number = tool_info.get('tool_number')
        
        if not tool_number:
            return jsonify({'error': 'Invalid QR code format'}), 400
        
        # Get current tool data from database
        conn = get_db_connection()
        if DB_TYPE == 'postgresql':
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM tools WHERE tool_number = %s', (tool_number,))
            columns = [desc[0] for desc in cursor.description]
            result = cursor.fetchone()
            tool = dict(zip(columns, result)) if result else None
        else:
            cursor = conn.cursor(pymysql.cursors.DictCursor)
            cursor.execute('SELECT * FROM tools WHERE tool_number = %s', (tool_number,))
            tool = cursor.fetchone()
        conn.close()
        
        if tool is None:
            return jsonify({'error': 'Tool not found in database'}), 404
        
        return jsonify({
            'tool_data': tool,
            'qr_data': tool_info
        })
        
    except json.JSONDecodeError:
        return jsonify({'error': 'Invalid QR code data'}), 400

if __name__ == '__main__':
    init_db()
    app.run(debug=DEBUG, host='0.0.0.0', port=5000)
