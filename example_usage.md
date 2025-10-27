# Example Usage Guide

This guide demonstrates how to use the automation system with real examples.

## Example 1: Adding a New Applicant

### Step 1: Add Data in Airtable

Manually add the following records:

**Applicants Table:**
- Applicant ID: (auto-generated)
- Other fields: (leave blank for now)

**Personal Details Table:**
- Applicant ID: Link to the applicant created above
- Full Name: Jane Doe
- Email: jane@example.com
- Location: New York, USA
- LinkedIn: https://linkedin.com/in/janedoe

**Work Experience Table:**
- Applicant ID: Link to the same applicant
- Company: Google
- Title: Senior Software Engineer
- Start Date: 2020-01-01
- End Date: (leave blank for current)
- Technologies: Python, JavaScript, AWS
- Description: Led backend development team

Add another work experience record:
- Company: Meta
- Title: Software Engineer
- Start Date: 2018-06-01
- End Date: 2019-12-31
- Technologies: Python, React, Docker

**Salary Preferences Table:**
- Applicant ID: Link to the same applicant
- Preferred Rate: 80
- Minimum Rate: 60
- Currency: USD
- Availability: 30
- Work Model: Remote

### Step 2: Compress to JSON

```bash
python compress_json.py --applicant-id 1
```

Expected output:
```
✓ Updated Compressed JSON for applicant 1
✓ Compression complete
```

### Step 3: Run LLM Evaluation

```bash
python llm_evaluate.py --applicant-id 1
```

Expected output:
```
Calling LLM for applicant 1...
Summary: Full-stack engineer with 5+ years at Google and Meta...
Score: 8
✓ Updated LLM evaluation for applicant 1
```

### Step 4: Run Shortlist Evaluation

```bash
python auto_shortlist.py --applicant-id 1
```

Expected output:
```
Evaluating applicant 1...
Shortlisted: True
Reason: PASSED: experience, compensation, location
  - Experience: Worked at tier-1 company
  - Compensation: Rate OK ($80.00/hr); Availability OK (30 hrs/wk)
  - Location: Location eligible: New York, USA
✓ Created shortlisted lead for applicant 1
```

### Step 5: Or Run the Complete Pipeline

```bash
python pipeline.py --applicant-id 1
```

## Example 2: Editing Applicant Data

### Scenario: Applicant changed availability from 30 to 15 hours/week

### Step 1: Edit in Airtable

Update the Salary Preferences record:
- Availability: 15 (changed from 30)

### Step 2: Recompress

```bash
python compress_json.py --applicant-id 1
```

### Step 3: Re-run Shortlist

The applicant should no longer pass the shortlist criteria:

```bash
python auto_shortlist.py --applicant-id 1
```

Expected output:
```
Evaluating applicant 1...
Shortlisted: False
Reason: PASSED: experience, location
FAILED: compensation
  - Experience: Worked at tier-1 company
  - Compensation: Rate OK ($80.00/hr); Availability low (15 hrs/wk, need 20+)
  - Location: Location eligible: New York, USA
```

## Example 3: Decompressing JSON

### Scenario: Need to restore applicant data from JSON backup

```bash
python decompress_json.py --applicant-id 1
```

Expected output:
```
✓ Updated Personal Details
✓ Updated 2 work experience records
✓ Updated Salary Preferences
✓ Decompression complete for applicant 1
```

## Example 4: Processing All Applicants

```bash
python auto_shortlist.py --all
```

Expected output:
```
Processing 5 applicants...

Evaluating applicant 1...
Shortlisted: True
...

Evaluating applicant 2...
Shortlisted: False
...

...
```

## Example 5: Running Specific Pipeline Steps

```bash
# Only compress and shortlist, skip LLM
python pipeline.py --applicant-id 1 --steps compress shortlist

# Only run LLM evaluation
python pipeline.py --applicant-id 1 --steps llm
```

## Example 6: Dry Run for Compression

Test compression without saving:

```bash
python compress_json.py --applicant-id 1 --dry-run
```

Expected output:
```
Compressed JSON (dry run):
{
  "applicant_id": 1,
  "personal": {
    "Full Name": "Jane Doe",
    "Email": "jane@example.com",
    ...
  },
  "experience": [...],
  "salary": {...}
}
```

## Troubleshooting Examples

### Error: "Applicant 1 not found"

Solution: Verify the Applicant ID exists in Airtable. The ID must be a numeric value.

### Error: "No compressed JSON found"

Solution: Run `compress_json.py` first before trying to decompress or evaluate.

### Error: "Invalid JSON for applicant 1"

Solution: Check the Compressed JSON field in Airtable. It may have been corrupted. Re-run compression.

### LLM Error: "API rate limit exceeded"

Solution: Wait a few minutes and retry. The script includes exponential backoff for retries.
