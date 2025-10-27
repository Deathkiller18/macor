# Airtable Setup Guide

This guide provides step-by-step instructions for setting up the Airtable base with all required tables and fields.

## Step 1: Create a New Base

1. Go to https://airtable.com
2. Click "Add a base" or "New base"
3. Name it "Contractor Applications"

## Step 2: Create the Applicants Table

1. The base starts with one table - rename it to "Applicants"
2. Add the following fields:

| Field Name | Field Type | Options |
|------------|------------|---------|
| Applicant ID | Auto Number | - |
| Compressed JSON | Long Text | - |
| Shortlist Status | Single Select | Options: Pending, Shortlisted, Rejected |
| LLM Summary | Long Text | - |
| LLM Score | Number | Format: Integer |
| LLM Follow-Ups | Long Text | - |
| Created At | Created Time | - |
| Last Updated | Last Modified Time | - |

## Step 3: Create the Personal Details Table

1. Click the "+" icon to add a new table
2. Name it "Personal Details"
3. Add the following fields:

| Field Name | Field Type | Options |
|------------|------------|---------|
| Applicant ID | Link to Another Record | Table: Applicants, Multiple: Unchecked |
| Full Name | Single Line Text | - |
| Email | Email | - |
| Location | Single Line Text | - |
| LinkedIn | URL | - |
| Phone | Phone Number | - |

## Step 4: Create the Work Experience Table

1. Add a new table named "Work Experience"
2. Add the following fields:

| Field Name | Field Type | Options |
|------------|------------|---------|
| Applicant ID | Link to Another Record | Table: Applicants, Multiple: Unchecked |
| Company | Single Line Text | - |
| Title | Single Line Text | - |
| Start Date | Date | - |
| End Date | Date | - |
| Technologies | Multiple Selects | Options: Python, JavaScript, Java, React, Node.js, AWS, Docker, Kubernetes, etc. |
| Description | Long Text | - |

## Step 5: Create the Salary Preferences Table

1. Add a new table named "Salary Preferences"
2. Add the following fields:

| Field Name | Field Type | Options |
|------------|------------|---------|
| Applicant ID | Link to Another Record | Table: Applicants, Multiple: Unchecked |
| Preferred Rate | Number | Format: Decimal, Precision: 2 |
| Minimum Rate | Number | Format: Decimal, Precision: 2 |
| Currency | Single Select | Options: USD, EUR, GBP, INR, CAD |
| Availability | Number | Format: Integer |
| Work Model | Single Select | Options: Remote, Hybrid, On-site |

## Step 6: Create the Shortlisted Leads Table

1. Add a new table named "Shortlisted Leads"
2. Add the following fields:

| Field Name | Field Type | Options |
|------------|------------|---------|
| Applicant | Link to Another Record | Table: Applicants, Multiple: Unchecked |
| Compressed JSON | Long Text | - |
| Score Reason | Long Text | - |
| Created At | Created Time | - |

## Step 7: Configure Table Relationships

1. Open the "Applicants" table
2. Click on the "Personal Details" linked field (if not visible, it's in the related table)
3. Verify that the relationship is one-to-one
4. Repeat for "Work Experience" (one-to-many) and "Salary Preferences" (one-to-one)

## Step 8: Get API Credentials

1. Go to https://airtable.com/api
2. Click on your base name
3. Copy the Base ID from the URL (starts with "app...")
4. Generate a Personal Access Token:
   - Go to https://airtable.com/create/tokens
   - Click "Create new token"
   - Name it "Automation Script"
   - Grant access to your base
   - Copy the token

## Step 9: Configure Environment

1. Create a `.env` file in the project root
2. Add the following:

```env
AIRTABLE_API_KEY=your_personal_access_token
AIRTABLE_BASE_ID=your_base_id
AIRTABLE_TABLE_APPLICANTS=Applicants
AIRTABLE_TABLE_PERSONAL=Personal Details
AIRTABLE_TABLE_WORK=Work Experience
AIRTABLE_TABLE_SALARY=Salary Preferences
AIRTABLE_TABLE_SHORTLISTED=Shortlisted Leads

DEEPSEEK_MODEL=Your_model_name
DEEPSEEK_API_KEY=your_key
```
note: change call_llm function based on model

## Step 10: Test the Setup

1. Manually add a test applicant in Airtable
2. Run the compression script to verify connectivity
3. Check that the Compressed JSON field is populated

## Troubleshooting

- **404 Errors**: Verify table names match exactly (case-sensitive)
- **Auth Errors**: Check API key is valid and has permissions
- **Link Errors**: Ensure relationship fields are properly configured
- **Date Errors**: Use consistent date formats (YYYY-MM-DD)
