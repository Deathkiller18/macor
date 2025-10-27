#!/usr/bin/env python3
"""
Auto-Shortlist Script
Automatically shortlists promising candidates based on defined rules.
"""

import os
import argparse
import json
from dotenv import load_dotenv
from pyairtable import Table
from shortlist_rules import evaluate_all

# Load environment variables
load_dotenv()

# Configuration
AIRTABLE_API_KEY = os.getenv('AIRTABLE_API_KEY')
AIRTABLE_BASE_ID = os.getenv('AIRTABLE_BASE_ID')
TABLE_APPLICANTS = os.getenv('AIRTABLE_TABLE_APPLICANTS', 'Applicants')
TABLE_SHORTLISTED = os.getenv('AIRTABLE_TABLE_SHORTLISTED', 'Shortlisted Leads')

def get_table(table_name):
    """Get Airtable table instance."""
    return Table(AIRTABLE_API_KEY, AIRTABLE_BASE_ID, table_name)

def process_applicant(applicant_id):
    """Process a single applicant for shortlisting."""
    applicants_table = get_table(TABLE_APPLICANTS)
    shortlisted_table = get_table(TABLE_SHORTLISTED)
    
    # Fetch applicant
    records = applicants_table.all(formula=f"{{Applicant ID}} = {applicant_id}")
    if not records:
        print(f"Applicant {applicant_id} not found")
        return
    
    applicant = records[0]
    compressed_json = applicant['fields'].get('Compressed JSON')
    
    if not compressed_json:
        print(f"Applicant {applicant_id} has no compressed JSON")
        return
    
    # Evaluate
    print(f"\nEvaluating applicant {applicant_id}...")
    result = evaluate_all(compressed_json)
    
    print(f"Shortlisted: {result['shortlisted']}")
    print(f"Reason: {result['score_reason']}")
    
    # Update shortlist status
    status = "Shortlisted" if result['shortlisted'] else "Pending"
    applicants_table.update(applicant['id'], {'Shortlist Status': status})
    
    # Create shortlisted lead if passed
    if result['shortlisted']:
        # Check if already exists
        existing = shortlisted_table.all(formula=f"{{Applicant}} = {applicant_id}")
        
        if not existing:
            shortlisted_table.create({
                'Applicant': [applicant['id']],
                'Compressed JSON': compressed_json,
                'Score Reason': result['score_reason']
            })
            print(f"✓ Created shortlisted lead for applicant {applicant_id}")
        else:
            # Update existing
            shortlisted_table.update(existing[0]['id'], {
                'Compressed JSON': compressed_json,
                'Score Reason': result['score_reason']
            })
            print(f"✓ Updated shortlisted lead for applicant {applicant_id}")

def process_all_applicants():
    """Process all applicants for shortlisting."""
    applicants_table = get_table(TABLE_APPLICANTS)
    
    # Get all applicants
    applicants = applicants_table.all()
    print(f"Processing {len(applicants)} applicants...")
    
    for applicant in applicants:
        applicant_id = applicant['fields'].get('Applicant ID')
        if applicant_id:
            try:
                process_applicant(applicant_id)
            except Exception as e:
                print(f"Error processing applicant {applicant_id}: {e}")

def main():
    parser = argparse.ArgumentParser(description='Auto-shortlist applicants')
    parser.add_argument('--applicant-id', type=int, help='Process single applicant by ID')
    parser.add_argument('--all', action='store_true', help='Process all applicants')
    
    args = parser.parse_args()
    
    if args.applicant_id:
        process_applicant(args.applicant_id)
    elif args.all:
        process_all_applicants()
    else:
        parser.print_help()
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
