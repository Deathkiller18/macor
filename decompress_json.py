
"""
JSON Decompression Script
Decompresses a JSON object back into normalized Airtable tables.
"""

import os
import json
import argparse
from dotenv import load_dotenv
from pyairtable import Api

# Load environment variables
load_dotenv()

# Configuration
AIRTABLE_API_KEY = os.getenv("AIRTABLE_API_KEY")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")
TABLE_APPLICANTS = os.getenv("AIRTABLE_TABLE_APPLICANTS", "Applicants")
TABLE_PERSONAL = os.getenv("AIRTABLE_TABLE_PERSONAL", "Personal Details")
TABLE_WORK = os.getenv("AIRTABLE_TABLE_WORK", "Work Experience")
TABLE_SALARY = os.getenv("AIRTABLE_TABLE_SALARY", "Salary Preferences")

# Initialize API client
api = Api(AIRTABLE_API_KEY)
base = api.base(AIRTABLE_BASE_ID)


def get_table(table_name):
    """Get Airtable table instance using new API method."""
    return base.table(table_name)


def fetch_applicant(applicant_id):
    """Fetch applicant record by numeric Applicant ID field."""
    applicants_table = get_table(TABLE_APPLICANTS)
    records = applicants_table.all(formula=f"{{Applicant ID}} = {applicant_id}")
    if not records:
        raise ValueError(f"Applicant {applicant_id} not found")
    return records[0]  # includes both 'id' and 'fields'


def get_compressed_json(applicant_id):
    """Get compressed JSON from the Applicants table."""
    applicant = fetch_applicant(applicant_id)
    json_str = applicant["fields"].get("Compressed JSON")
    if not json_str:
        raise ValueError(f"No compressed JSON found for applicant {applicant_id}")
    return json.loads(json_str), applicant["id"]  # return JSON + record ID


def get_record_by_applicant(table_name, applicant_id):
    """Return (record_id, fields) tuple for the first match."""
    table = get_table(table_name)
    records = table.all(formula=f"{{Applicant ID}} = {applicant_id}")
    return (records[0]["id"], records[0]["fields"]) if records else (None, {})


def get_work_experience_records(table, applicant_id):
    """Return all (record_id, fields) pairs for the applicant."""
    records = table.all(formula=f"{{Applicant ID}} = {applicant_id}")
    return [(r["id"], r["fields"]) for r in records]


def sanitize_data(data):
    """Remove computed/read-only fields that Airtable cannot accept."""
    invalid_fields = {"sr no", "Attachment Summary", "Created At", "Last Updated"}
    return {k: v for k, v in data.items() if k not in invalid_fields and v is not None}


def decompress_json(applicant_id):
    """Decompress JSON back into normalized tables."""
    data, applicant_record_id = get_compressed_json(applicant_id)

    # PERSONAL DETAILS
    if data.get("personal"):
        personal_table = get_table(TABLE_PERSONAL)
        personal_data = sanitize_data(data["personal"].copy())
        personal_data["Applicant ID"] = [applicant_record_id]  # ✅ Use record ID instead of numeric ID

        record_id, _ = get_record_by_applicant(TABLE_PERSONAL, applicant_id)
        if record_id:
            personal_table.update(record_id, personal_data)
            print("✓ Updated Personal Details")
        else:
            personal_table.create(personal_data)
            print("✓ Created Personal Details")

    # WORK EXPERIENCE
    if data.get("experience"):
        work_table = get_table(TABLE_WORK)
        existing_records = get_work_experience_records(work_table, applicant_id)
        existing_ids = [rid for rid, _ in existing_records]

        for idx, exp in enumerate(data["experience"]):
            exp_data = sanitize_data(exp.copy())
            exp_data["Applicant ID"] = [applicant_record_id]  # ✅ Correct record link
            if idx < len(existing_ids):
                work_table.update(existing_ids[idx], exp_data)
            else:
                work_table.create(exp_data)

        for old_id in existing_ids[len(data["experience"]) :]:
            work_table.delete(old_id)

        print(f"✓ Updated {len(data['experience'])} work experience records")

    # SALARY
    if data.get("salary"):
        salary_table = get_table(TABLE_SALARY)
        salary_data = sanitize_data(data["salary"].copy())
        salary_data["Applicant ID"] = [applicant_record_id]  # ✅ Correct record link

        record_id, _ = get_record_by_applicant(TABLE_SALARY, applicant_id)
        if record_id:
            salary_table.update(record_id, salary_data)
            print("✓ Updated Salary Preferences")
        else:
            salary_table.create(salary_data)
            print("✓ Created Salary Preferences")

    print(f"✓ Decompression complete for applicant {applicant_id}")


def main():
    parser = argparse.ArgumentParser(description="Decompress JSON back to Airtable tables")
    parser.add_argument("--applicant-id", type=int, required=True, help="Applicant ID to decompress")
    args = parser.parse_args()

    try:
        decompress_json(args.applicant_id)
    except Exception as e:
        print(f"Error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    exit(main())
