#!/usr/bin/env python3
"""
LLM Evaluation Script
Uses an LLM to evaluate, enrich, and sanity-check each application.
"""

import os
import json
import argparse
import time
import re
from dotenv import load_dotenv
from pyairtable import Table
import requests

# Load environment variables
load_dotenv()

# Configuration
AIRTABLE_API_KEY = os.getenv('AIRTABLE_API_KEY')
AIRTABLE_BASE_ID = os.getenv('AIRTABLE_BASE_ID')
TABLE_APPLICANTS = os.getenv('AIRTABLE_TABLE_APPLICANTS', 'Applicants')
DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY')
DEEPSEEK_MODEL = os.getenv('DEEPSEEK_MODEL', 'deepseek-chat')

# Constants
MAX_TOKENS = 2000
MAX_RETRIES = 3
RETRY_DELAY_BASE = 2  # Base delay for exponential backoff

def get_table(table_name):
    """Get Airtable table instance."""
    return Table(AIRTABLE_API_KEY, AIRTABLE_BASE_ID, table_name)

def load_prompt():
    """Load LLM prompt from file or use default."""
    prompt_file = 'llm_prompt.txt'
    
    if os.path.exists(prompt_file):
        with open(prompt_file, 'r') as f:
            return f.read()
    
    # Default prompt
    return """You are a recruiting analyst. Given this JSON applicant profile, do four things:

1. Provide a concise 75-word summary.
2. Rate overall candidate quality from 1-10 (higher is better).
3. List any data gaps or inconsistencies you notice.
4. Suggest up to three follow-up questions to clarify gaps.

Return exactly in this format:
Summary: <text>
Score: <integer>
Issues: <comma-separated list or 'None'>
Follow-Ups: <bullet list>

Here is the applicant data:"""

def parse_llm_response(response_text):
    """Parse LLM response into structured output."""
    result = {
        'summary': '',
        'score': None,
        'issues': '',
        'follow_ups': ''
    }
    
    # Extract summary
    summary_match = re.search(r'Summary:\s*(.+?)(?=Score:|$)', response_text, re.DOTALL)
    if summary_match:
        result['summary'] = summary_match.group(1).strip()
    
    # Extract score
    score_match = re.search(r'Score:\s*(\d+)', response_text)
    if score_match:
        try:
            result['score'] = int(score_match.group(1))
        except:
            pass
    
    # Extract issues
    issues_match = re.search(r'Issues:\s*(.+?)(?=Follow-Ups:|$)', response_text, re.DOTALL)
    if issues_match:
        result['issues'] = issues_match.group(1).strip()
    
    # Extract follow-ups
    followups_match = re.search(r'Follow-Ups:\s*(.+?)$', response_text, re.DOTALL)
    if followups_match:
        result['follow_ups'] = followups_match.group(1).strip()
    
    return result

def call_llm(json_data):
    """Call DeepSeek via SambaNova API."""
    from sambanova import SambaNova

    # Load evaluation prompt
    prompt = load_prompt()
    full_prompt = f"{prompt}\n\n{json.dumps(json_data, indent=2)}"

    # Initialize SambaNova client
    client = SambaNova(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.sambanova.ai/v1",
    )

    # Prepare chat messages
    messages = [
        {"role": "system", "content": "You are a recruiting analyst. Provide structured, concise evaluations."},
        {"role": "user", "content": full_prompt}
    ]

    # Retry logic with exponential backoff
    for attempt in range(MAX_RETRIES):
        try:
            response = client.chat.completions.create(
                model=os.getenv("DEEPSEEK_MODEL", "DeepSeek-V3.1"),
                messages=messages,
                temperature=0.3,
                top_p=0.9,
                max_tokens=MAX_TOKENS  # ✅ correct argument name
            )

            # Extract message content safely
            if hasattr(response, "choices") and response.choices:
                return response.choices[0].message.content

        except Exception as e:
            if attempt < MAX_RETRIES - 1:
                delay = RETRY_DELAY_BASE ** (attempt + 1)
                print(f"Retry {attempt + 1}/{MAX_RETRIES} after {delay}s delay... ({e})")
                time.sleep(delay)
            else:
                raise e

    return None



def evaluate_applicant(applicant_id):
    """Evaluate a single applicant using LLM."""
    applicants_table = get_table(TABLE_APPLICANTS)
    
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
    
    # Parse JSON
    try:
        json_data = json.loads(compressed_json)
    except:
        print(f"Invalid JSON for applicant {applicant_id}")
        return
    
    print(f"Calling LLM for applicant {applicant_id}...")
    
    try:
        # Call LLM
        response = call_llm(json_data)
        
        if not response:
            print(f"Failed to get LLM response for applicant {applicant_id}")
            return
        
        # Parse response
        result = parse_llm_response(response)
        
        print(f"Summary: {result['summary'][:100]}...")
        print(f"Score: {result['score']}")
        
        # Update applicant
        applicants_table.update(applicant['id'], {
            'LLM Summary': result['summary'],
            'LLM Score': result['score'],
            'LLM Follow-Ups': result['follow_ups']
        })
        
        print(f"✓ Updated LLM evaluation for applicant {applicant_id}")
        
    except Exception as e:
        print(f"Error evaluating applicant {applicant_id}: {e}")

def main():
    parser = argparse.ArgumentParser(description='Evaluate applicants using LLM')
    parser.add_argument('--applicant-id', type=int, required=True, help='Applicant ID to evaluate')
    
    args = parser.parse_args()
    
    try:
        evaluate_applicant(args.applicant_id)
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
