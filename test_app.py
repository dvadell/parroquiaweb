import unittest
import os
import tempfile
from datetime import datetime
import sqlite3

# Import the app
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from app import app, init_db, parse_date

class TestApp(unittest.TestCase):
    def setUp(self):
        # Create a temporary database for testing
        self.db_fd, self.db_path = tempfile.mkstemp()
        os.close(self.db_fd)
        
        # Set the database path to our temp file
        import app
        app.DB_PATH = self.db_path
        
        # Initialize the database
        init_db()
        
        # Create test client
        self.app = app.app.test_client()
        self.app_context = app.app.app_context()
        self.app_context.push()

    def tearDown(self):
        # Clean up
        os.unlink(self.db_path)
        self.app_context.pop()

    def test_init_db(self):
        """Test database initialization"""
        # Database should exist and be accessible
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='qr_entries';")
        result = c.fetchone()
        self.assertIsNotNone(result)
        conn.close()

    def test_parse_date_with_none(self):
        """Test parse_date with None input"""
        result = parse_date(None)
        self.assertIsInstance(result, datetime)

    def test_parse_date_with_timestamp(self):
        """Test parse_date with timestamp input"""
        timestamp = 1609459200  # 2021-01-01 00:00:00 UTC
        result = parse_date(str(timestamp))
        expected = datetime.fromtimestamp(timestamp)
        self.assertEqual(result, expected)

    def test_parse_date_with_iso_format(self):
        """Test parse_date with ISO format input"""
        iso_string = "2021-01-01T00:00:00Z"
        result = parse_date(iso_string)
        expected = datetime.fromisoformat("2021-01-01T00:00:00+00:00")
        self.assertEqual(result, expected)

    def test_parse_date_with_invalid_input(self):
        """Test parse_date with invalid input"""
        result = parse_date("invalid-date")
        # Should default to current time
        self.assertIsInstance(result, datetime)

    def test_create_qr_entry_success(self):
        """Test successful QR entry creation"""
        data = {
            'qr': 'test-qr-code',
            'location': 'test-location'
        }
        
        response = self.app.post('/api/qr', 
                                json=data,
                                content_type='application/json')
        
        self.assertEqual(response.status_code, 201)
        json_data = response.get_json()
        self.assertEqual(json_data['message'], 'QR entry created successfully')
        self.assertEqual(json_data['qr'], 'test-qr-code')
        self.assertEqual(json_data['location'], 'test-location')

    def test_create_qr_entry_missing_fields(self):
        """Test QR entry creation with missing fields"""
        # Missing qr field
        data = {
            'location': 'test-location'
        }
        
        response = self.app.post('/api/qr', 
                                json=data,
                                content_type='application/json')
        
        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertIn('error', json_data)

        # Missing location field
        data = {
            'qr': 'test-qr-code'
        }
        
        response = self.app.post('/api/qr', 
                                json=data,
                                content_type='application/json')
        
        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertIn('error', json_data)

    def test_create_qr_entry_with_date(self):
        """Test QR entry creation with date parameter"""
        data = {
            'qr': 'test-qr-code',
            'location': 'test-location',
            'date': '2021-01-01T00:00:00Z'
        }
        
        response = self.app.post('/api/qr', 
                                json=data,
                                content_type='application/json')
        
        self.assertEqual(response.status_code, 201)
        json_data = response.get_json()
        self.assertEqual(json_data['message'], 'QR entry created successfully')
        self.assertEqual(json_data['qr'], 'test-qr-code')
        self.assertEqual(json_data['location'], 'test-location')

if __name__ == '__main__':
    unittest.main()
