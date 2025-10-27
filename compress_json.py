# """
# JSON Compression Script
# Compresses data from multiple linked Airtable tables into a single JSON object.
# """

# import os
# import json
# import argparse
# from dotenv import load_dotenv
# from pyairtable import Table

# # Load environment variables
# load_dotenv()

# # Configuration
# AIRTABLE_API_KEY = os.getenv('AIRTABLE_API_KEY')
# AIRTABLE_BASE_ID = os.getenv('AIRTABLE_BASE_ID')
# TABLE_APPLICANTS = os.getenv('AIRTABLE_TABLE_APPLICANTS', 'Applicants')
# TABLE_PERSONAL = os.getenv('AIRTABLE_TABLE_PERSONAL', 'Personal Details')
# TABLE_WORK = os.getenv('AIRTABLE_TABLE_WORK', 'Work Experience')
# TABLE_SALARY = os.getenv('AIRTABLE_TABLE_SALARY', 'Salary Preferences')

# def get_table(table_name):
#     """Get Airtable table instance."""
#     return Table(AIRTABLE_API_KEY, AIRTABLE_BASE_ID, table_name)

# def fetch_applicant(applicant_id):
#     """Fetch applicant record by ID."""
#     applicants_table = get_table(TABLE_APPLICANTS)
#     records = applicants_table.all(formula=f"{{Applicant ID}} = {applicant_id}")
    
#     if not records:
#         raise ValueError(f"Applicant {applicant_id} not found")
    
#     return records[0]

# def fetch_linked_records(table_name, applicant_id):
#     """Fetch all linked records for an applicant."""
#     table = get_table(table_name)
#     records = table.all(formula=f"{{Applicant ID}} = {applicant_id}")
#     return [record['fields'] for record in records]

# def compress_to_json(applicant_id):
#     """
#     Compress applicant data from multiple tables into a single JSON object.
    
#     Args:
#         applicant_id: The ID of the applicant to compress
        
#     Returns:
#         str: JSON string representation of the compressed data
#     """
#     # Fetch applicant record
#     applicant_record = fetch_applicant(applicant_id)
#     applicant_fields = applicant_record['fields']
    
#     # Fetch linked records
#     personal_records = fetch_linked_records(TABLE_PERSONAL, applicant_id)
#     work_records = fetch_linked_records(TABLE_WORK, applicant_id)
#     salary_records = fetch_linked_records(TABLE_SALARY, applicant_id)
    
#     # Build JSON structure
#     compressed_data = {
#         'applicant_id': applicant_id,
#         'personal': personal_records[0] if personal_records else {},
#         'experience': work_records if work_records else [],
#         'salary': salary_records[0] if salary_records else {},
#         'metadata': {
#             'created_at': applicant_fields.get('Created At'),
#             'last_updated': applicant_fields.get('Last Updated'),
#         }
#     }
    
#     # Remove internal fields
#     for key in list(compressed_data['personal'].keys()):
#         if 'Applicant ID' in key:
#             del compressed_data['personal'][key]
    
#     for exp in compressed_data['experience']:
#         for key in list(exp.keys()):
#             if 'Applicant ID' in key:
#                 del exp[key]
    
#     for key in list(compressed_data['salary'].keys()):
#         if 'Applicant ID' in key:
#             del compressed_data['salary'][key]
    
#     return json.dumps(compressed_data, indent=2, default=str)

# def update_applicant_json(applicant_id, json_str):
#     """Update the compressed JSON field in the Applicants table."""
#     applicants_table = get_table(TABLE_APPLICANTS)
#     applicants_table.update(applicant_id, {'Compressed JSON': json_str})
#     print(f"✓ Updated Compressed JSON for applicant {applicant_id}")

# def main():
#     parser = argparse.ArgumentParser(description='Compress applicant data to JSON')
#     parser.add_argument('--applicant-id', type=int, required=True, help='Applicant ID to compress')
#     parser.add_argument('--dry-run', action='store_true', help='Print JSON without saving')
    
#     args = parser.parse_args()
    
#     try:
#         # Compress to JSON
#         json_str = compress_to_json(args.applicant_id)
        
#         if args.dry_run:
#             print("Compressed JSON (dry run):")
#             print(json_str)
#         else:
#             # Update Airtable
#             update_applicant_json(args.applicant_id, json_str)
#             print("✓ Compression complete")
    
#     except Exception as e:
#         print(f"Error: {e}")
#         return 1
    
#     return 0

# if __name__ == '__main__':
#     exit(main())

"""
JSON Compression Script
Compresses data from multiple linked Airtable tables into a single JSON object.
"""

import os
import json
import argparse
from dotenv import load_dotenv
from pyairtable import Api

# Load environment variables
load_dotenv()

# Configuration
AIRTABLE_API_KEY = os.getenv('AIRTABLE_API_KEY')
AIRTABLE_BASE_ID = os.getenv('AIRTABLE_BASE_ID')
TABLE_APPLICANTS = os.getenv('AIRTABLE_TABLE_APPLICANTS', 'Applicants')
TABLE_PERSONAL = os.getenv('AIRTABLE_TABLE_PERSONAL', 'Personal Details')
TABLE_WORK = os.getenv('AIRTABLE_TABLE_WORK', 'Work Experience')
TABLE_SALARY = os.getenv('AIRTABLE_TABLE_SALARY', 'Salary Preferences')


def get_table(table_name):
    """Get Airtable table instance using modern API syntax."""
    api = Api(AIRTABLE_API_KEY)
    return api.table(AIRTABLE_BASE_ID, table_name)


def fetch_applicant(applicant_id):
    """Fetch applicant record by Applicant ID."""
    applicants_table = get_table(TABLE_APPLICANTS)
    records = applicants_table.all(formula=f"{{Applicant ID}} = {applicant_id}")
    
    if not records:
        raise ValueError(f"Applicant {applicant_id} not found")
    
    return records[0]  # Contains 'id' and 'fields'


def fetch_linked_records(table_name, applicant_id):
    """Fetch all linked records for an applicant."""
    table = get_table(table_name)
    records = table.all(formula=f"{{Applicant ID}} = {applicant_id}")
    return [record['fields'] for record in records]


def compress_to_json(applicant_id):
    """
    Compress applicant data from multiple tables into a single JSON object.
    
    Args:
        applicant_id: The ID of the applicant to compress
        
    Returns:
        tuple: (json_string, applicant_record)
    """
    # Fetch applicant record
    applicant_record = fetch_applicant(applicant_id)
    applicant_fields = applicant_record['fields']
    
    # Fetch linked records
    personal_records = fetch_linked_records(TABLE_PERSONAL, applicant_id)
    work_records = fetch_linked_records(TABLE_WORK, applicant_id)
    salary_records = fetch_linked_records(TABLE_SALARY, applicant_id)
    
    # Build JSON structure
    compressed_data = {
        'applicant_id': applicant_id,
        'personal': personal_records[0] if personal_records else {},
        'experience': work_records if work_records else [],
        'salary': salary_records[0] if salary_records else {},
        'metadata': {
            'created_at': applicant_fields.get('Created At'),
            'last_updated': applicant_fields.get('Last Updated'),
        }
    }
    
    # Remove internal linking fields
    for key in list(compressed_data['personal'].keys()):
        if 'Applicant ID' in key:
            del compressed_data['personal'][key]
    
    for exp in compressed_data['experience']:
        for key in list(exp.keys()):
            if 'Applicant ID' in key:
                del exp[key]
    
    for key in list(compressed_data['salary'].keys()):
        if 'Applicant ID' in key:
            del compressed_data['salary'][key]
    
    return json.dumps(compressed_data, indent=2, default=str), applicant_record


def update_applicant_json(applicant_record, json_str):
    """Update the compressed JSON field in the Applicants table using record ID."""
    applicants_table = get_table(TABLE_APPLICANTS)
    record_id = applicant_record['id']  # internal Airtable record ID
    applicants_table.update(record_id, {'Compressed JSON': json_str})
    print(f"✓ Updated Compressed JSON for applicant record {record_id}")


def main():
    parser = argparse.ArgumentParser(description='Compress applicant data to JSON')
    parser.add_argument('--applicant-id', type=int, required=True, help='Applicant ID to compress')
    parser.add_argument('--dry-run', action='store_true', help='Print JSON without saving')
    
    args = parser.parse_args()
    
    try:
        # Compress to JSON
        json_str, applicant_record = compress_to_json(args.applicant_id)
        
        if args.dry_run:
            print("Compressed JSON (dry run):")
            print(json_str)
        else:
            # Update Airtable
            update_applicant_json(applicant_record, json_str)
            print("✓ Compression complete")
    
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
