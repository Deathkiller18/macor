# Airtable Multi-Table Form + JSON Automation System

## Overview

This system implements a contractor-application data model using Airtable with multi-table form flows, JSON compression/decompression, automated shortlisting, and LLM-powered evaluation.

## Airtable Schema

### Tables

1. **Applicants** (Parent Table)
   - Primary Key: `Applicant ID` (Auto Number)
   - `Compressed JSON` (Long Text)
   - `Shortlist Status` (Single Select: "Pending", "Shortlisted", "Rejected")
   - `LLM Summary` (Long Text)
   - `LLM Score` (Number)
   - `LLM Follow-Ups` (Long Text)
   - `Created At` (Created Time)
   - `Last Updated` (Last Modified Time)

2. **Personal Details** (Linked Table)
   - `Applicant ID` (Link to Applicants)
   - `Full Name` (Single Line Text)
   - `Email` (Email)
   - `Location` (Single Line Text)
   - `LinkedIn` (URL)
   - `Phone` (Phone Number)

3. **Work Experience** (Linked Table)
   - `Applicant ID` (Link to Applicants)
   - `Company` (Single Line Text)
   - `Title` (Single Line Text)
   - `Start Date` (Date)
   - `End Date` (Date, can be blank for current)
   - `Technologies` (Multiple Selects)
   - `Description` (Long Text)

4. **Salary Preferences** (Linked Table)
   - `Applicant ID` (Link to Applicants)
   - `Preferred Rate` (Number)
   - `Minimum Rate` (Number)
   - `Currency` (Single Select: "USD", "EUR", "GBP", "INR", "CAD")
   - `Availability` (Number, hours per week)
   - `Work Model` (Single Select: "Remote", "Hybrid", "On-site")

5. **Shortlisted Leads** (Linked Table)
   - `Applicant` (Link to Applicants)
   - `Compressed JSON` (Long Text)
   - `Score Reason` (Long Text)
   - `Created At` (Created Time)

## Setup Instructions

### 1. Create Airtable Base

1. Create a new base in Airtable
2. Create the five tables with fields as specified above
3. Set up relationships by linking Applicant ID fields to Applicants table
4. Create three forms (one each for Personal Details, Work Experience, Salary Preferences)

### 2. Environment Setup

```bash
# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

Create a `.env` file with your API credentials:

```env
AIRTABLE_API_KEY=your_airtable_api_key
AIRTABLE_BASE_ID=your_base_id
AIRTABLE_TABLE_APPLICANTS=Applicants
AIRTABLE_TABLE_PERSONAL=Personal Details
AIRTABLE_TABLE_WORK=Work Experience
AIRTABLE_TABLE_SALARY=Salary Preferences
AIRTABLE_TABLE_SHORTLISTED=Shortlisted Leads

DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_MODEL=deepseek-chat
```

## Usage

### 1. JSON Compression

Run the compression script to consolidate linked records into a single JSON object:

```bash
python compress_json.py --applicant-id 1
```

### 2. JSON Decompression

Restore the JSON back into normalized tables:

```bash
python decompress_json.py --applicant-id 1
```

### 3. LLM Evaluation

Evaluate an applicant using the LLM:

```bash
python llm_evaluate.py --applicant-id 1
```

### 4. Auto-Shortlist

Run the shortlisting automation:

```bash
python auto_shortlist.py --applicant-id 1
```

Or run for all applicants:

```bash
python auto_shortlist.py --all
```

### 5. Complete Pipeline

Run all steps for an applicant:

```bash
python pipeline.py --applicant-id 1
```

## Automation Details

### JSON Compression

The compression script:
1. Fetches applicant record and all linked records
2. Builds a structured JSON object with sections: personal, experience, salary
3. Saves to the `Compressed JSON` field in the Applicants table

### JSON Decompression

The decompression script:
1. Reads `Compressed JSON` field
2. Parses JSON structure
3. Upserts records in child tables
4. Re-establishes links

### Shortlist Rules

Candidates are shortlisted if ALL criteria are met:

1. **Experience**: ≥4 years total OR worked at a Tier-1 company (Google, Meta, OpenAI, Amazon, Apple, Microsoft, Netflix)
2. **Compensation**: Preferred Rate ≤ $100 USD/hour AND Availability ≥ 20 hrs/week
3. **Location**: Must be in US, Canada, UK, Germany, or India

### LLM Integration

The LLM evaluation provides:
- **Summary**: Concise 75-word summary of the candidate
- **Score**: Quality rating from 1-10
- **Issues**: Data gaps or inconsistencies
- **Follow-ups**: Up to three suggested questions

Budget guardrails:
- Token limit per call: 2000
- Exponential backoff on retries (up to 3 attempts)
- Skips evaluation if JSON hasn't changed

## Extending the System

### Adding Shortlist Criteria

Edit `shortlist_rules.py` to modify criteria:

```python
def evaluate_experience(years, companies):
    # Modify logic here
    pass
```

### Customizing LLM Prompts

Edit `llm_prompt.txt` to change the evaluation prompt.

### Adding New Fields

1. Add fields to Airtable tables
2. Update `compress_json.py` to include new fields
3. Update `decompress_json.py` to handle new fields
4. Update shortlist rules if needed

## Troubleshooting

### API Errors

- Verify API keys in `.env`
- Check API rate limits
- Ensure base ID and table names are correct

### JSON Issues

- Validate JSON structure
- Check linked record integrity
- Verify field types match expected values

### LLM Failures

- Check API key and billing
- Monitor token usage
- Review error logs in `logs/`

## Security

- Never commit `.env` to version control
- Use environment variables for secrets
- Rotate API keys regularly
- Implement rate limiting for production use
