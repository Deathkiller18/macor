# Quick Start Guide

Get up and running with the Airtable Multi-Table Form + JSON Automation System in 15 minutes.

## Prerequisites

- Python 3.8 or higher
- Airtable account (free tier works)
- DeepSeek API key (optional, for LLM features)

## Installation (5 minutes)

### 1. Clone or Download
```bash
# If using Git
git clone <repository-url>
cd airtable-automation

# Or download and extract ZIP file
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up Airtable Base

**Option A: Use Setup Guide** (Recommended for first-time users)
Follow `setup_airtable.md` for detailed step-by-step instructions.

**Option B: Quick Setup** (If familiar with Airtable)
1. Create a new base
2. Create tables with these exact names:
   - Applicants
   - Personal Details
   - Work Experience
   - Salary Preferences
   - Shortlisted Leads
3. Add fields as specified in `README.md`

### 4. Get API Credentials

**Airtable:**
1. Visit https://airtable.com/api
2. Select your base
3. Copy the Base ID (starts with "app...")
4. Go to https://airtable.com/create/tokens
5. Create a new token with access to your base
6. Copy the token

**DeepSeek:** (Optional)
1. Visit https://platform.deepseek.com/api-keys
2. Create a new API key
3. Copy the key

### 5. Configure Environment

Create a `.env` file in the project root:

```env
AIRTABLE_API_KEY=pat_xxxxx_your_token_here
AIRTABLE_BASE_ID=app_xxxxx_your_base_id_here
AIRTABLE_TABLE_APPLICANTS=Applicants
AIRTABLE_TABLE_PERSONAL=Personal Details
AIRTABLE_TABLE_WORK=Work Experience
AIRTABLE_TABLE_SALARY=Salary Preferences
AIRTABLE_TABLE_SHORTLISTED=Shortlisted Leads

DEEPSEEK_API_KEY=sk-xxxxx_your_deepseek_key_here
DEEPSEEK_MODEL=deepseek-chat
```

## Testing (5 minutes)

### 1. Add Test Data in Airtable

Manually add one test applicant:

**Applicants Table:**
- Applicant ID: 1 (auto-generated)

**Personal Details Table:**
- Applicant ID: 1 (link to applicant)
- Full Name: Test User
- Email: test@example.com
- Location: San Francisco, USA

**Work Experience Table:**
- Applicant ID: 1 (link to applicant)
- Company: Google
- Title: Software Engineer
- Start Date: 2020-01-01
- Technologies: Python, JavaScript

**Salary Preferences Table:**
- Applicant ID: 1 (link to applicant)
- Preferred Rate: 75
- Currency: USD
- Availability: 30
- Work Model: Remote

### 2. Run Compression

```bash
python compress_json.py --applicant-id 1
```

Expected output:
```
✓ Updated Compressed JSON for applicant 1
✓ Compression complete
```

Check Airtable - the "Compressed JSON" field should now contain data.

### 3. Test Shortlisting

```bash
python auto_shortlist.py --applicant-id 1
```

Expected output:
```
Evaluating applicant 1...
Shortlisted: True
Reason: PASSED: experience, compensation, location
...
✓ Created shortlisted lead for applicant 1
```

### 4. Test LLM Evaluation (Optional)

```bash
python llm_evaluate.py --applicant-id 1
```

Expected output:
```
Calling LLM for applicant 1...
Summary: ...
Score: 8
✓ Updated LLM evaluation for applicant 1
```

### 5. Run Complete Pipeline

```bash
python pipeline.py --applicant-id 1
```

Expected output:
```
Running pipeline for applicant 1
Steps: compress, llm, shortlist
============================================================

[1/3] Compressing JSON...
✓ Compression complete

[2/3] Running LLM evaluation...
✓ LLM evaluation complete

[3/3] Running shortlist evaluation...
✓ Shortlist evaluation complete

============================================================
✓ Pipeline complete
```

## Verification (2 minutes)

Check Airtable to verify all fields are populated:
1. **Applicants table**: Compressed JSON, LLM Summary, LLM Score, Shortlist Status
2. **Shortlisted Leads table**: Should have one record linked to your applicant

## Troubleshooting

### "Module not found" error
```bash
pip install -r requirements.txt
```

### "Applicant not found" error
- Check that Applicant ID is correct
- Verify you're using the correct Base ID in `.env`

### API authentication error
- Verify API keys in `.env` are correct
- Check that Airtable token has access to the base

### JSON field is empty
- Make sure you added data to child tables (Personal Details, Work Experience, Salary Preferences)
- Verify that Applicant ID links are correct

## Next Steps

1. **Read Documentation**: See `README.md` for full feature list
2. **Review Architecture**: Check `ARCHITECTURE.md` for system design
3. **Explore Examples**: See `example_usage.md` for use cases
4. **Customize**: Edit `shortlist_rules.py` to adjust criteria

## Common Workflows

### Adding a New Applicant
1. Add records to all three child tables (Personal Details, Work Experience, Salary Preferences)
2. Link them to a new Applicants record
3. Run: `python pipeline.py --applicant-id <ID>`

### Updating Applicant Data
1. Edit data in Airtable
2. Run: `python compress_json.py --applicant-id <ID>`
3. Run: `python auto_shortlist.py --applicant-id <ID>`

### Processing All Applicants
```bash
python auto_shortlist.py --all
```

### Viewing Compressed JSON
```bash
python compress_json.py --applicant-id 1 --dry-run
```

## Getting Help

- Check error messages for specific issues
- Review documentation files in project root
- Verify environment variables in `.env`
- Ensure Airtable tables match schema in `README.md`

## What's Next?

You're ready to use the system! Here are some ideas:
- Add more applicants
- Customize shortlist criteria in `shortlist_rules.py`
- Modify LLM prompt in `llm_prompt.txt`
- Set up automated scheduling (cron, GitHub Actions, etc.)
- Integrate with other tools (Slack notifications, email, etc.)

Happy automating!
