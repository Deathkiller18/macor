#!/usr/bin/env python3
"""
Complete Pipeline Script
Runs all automation steps for an applicant: compression, LLM evaluation, and shortlisting.
"""

import sys
import argparse
from compress_json import compress_to_json, update_applicant_json
from llm_evaluate import evaluate_applicant
from auto_shortlist import process_applicant

def run_pipeline(applicant_id, steps=None):
    """
    Run the complete pipeline for an applicant.
    
    Args:
        applicant_id: ID of the applicant to process
        steps: List of steps to run ('compress', 'llm', 'shortlist'), or None for all
    """
    if steps is None:
        steps = ['compress', 'llm', 'shortlist']
    
    print(f"Running pipeline for applicant {applicant_id}")
    print(f"Steps: {', '.join(steps)}")
    print("=" * 60)
    
    # Step 1: Compress JSON
    if 'compress' in steps:
        print("\n[1/3] Compressing JSON...")
        try:
            json_str, applicant_record = compress_to_json(applicant_id)
            update_applicant_json(applicant_record, json_str)
            print("✓ Compression complete")
        except Exception as e:
            print(f"✗ Compression failed: {e}")
            return 1

    
    # Step 2: LLM Evaluation
    if 'llm' in steps:
        print("\n[2/3] Running LLM evaluation...")
        try:
            evaluate_applicant(applicant_id)
            print("✓ LLM evaluation complete")
        except Exception as e:
            print(f"✗ LLM evaluation failed: {e}")
            # Continue even if LLM fails
            pass
    
    # Step 3: Auto-shortlist
    if 'shortlist' in steps:
        print("\n[3/3] Running shortlist evaluation...")
        try:
            process_applicant(applicant_id)
            print("✓ Shortlist evaluation complete")
        except Exception as e:
            print(f"✗ Shortlist evaluation failed: {e}")
            return 1
    
    print("\n" + "=" * 60)
    print("✓ Pipeline complete")
    
    return 0

def main():
    parser = argparse.ArgumentParser(description='Run complete pipeline for an applicant')
    parser.add_argument('--applicant-id', type=int, required=True, help='Applicant ID')
    parser.add_argument('--steps', nargs='+', choices=['compress', 'llm', 'shortlist'],
                        help='Specific steps to run (default: all)')
    
    args = parser.parse_args()
    
    return run_pipeline(args.applicant_id, args.steps)

if __name__ == '__main__':
    sys.exit(main())
