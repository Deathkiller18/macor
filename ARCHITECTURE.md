# System Architecture

## Overview

This system implements a contractor application management system using Airtable as the data store with Python automation scripts that handle JSON compression/decompression, automated shortlisting, and LLM-powered evaluation.

## Architecture Diagram

```
┌─────────────────┐
│   Airtable      │
│   (Data Store)  │
└────────┬────────┘
         │
    ┌────┴─────┐
    │  Tables  │
    └────┬─────┘
         │
    ┌────┴──────────────────────────────────┐
    │                                        │
┌───┴────┐  ┌──────────────┐  ┌───────────┐
│Applicants│ │Personal     │  │Work       │
│ (Parent)│ │Details (1:1) │  │Experience │
│         │ │              │  │ (1:many)  │
└────┬────┘ └──────────────┘  └─────┬─────┘
     │                               │
     │  ┌─────────────────────┐     │
     └──┤Salary Preferences(1:1)    │
        │Shortlisted Leads    │     │
        └─────────────────────┘     │
                                    │
┌───────────────────────────────────┘
│
│ Python Scripts
│
├─── compress_json.py       (Data Consolidation)
├─── decompress_json.py     (Data Restoration)
├─── shortlist_rules.py     (Business Logic)
├─── auto_shortlist.py      (Automated Filtering)
├─── llm_evaluate.py        (AI Evaluation)
└─── pipeline.py            (Orchestration)
```

## Data Flow

### 1. Data Collection
- Applicant data entered via Airtable forms or manual entry
- Data stored across three linked child tables (Personal Details, Work Experience, Salary Preferences)
- Each child table linked to parent Applicants table via Applicant ID

### 2. Compression
- `compress_json.py` fetches all linked records
- Consolidates into single JSON structure
- Stores in Applicants.Compressed JSON field

### 3. Evaluation
- `llm_evaluate.py` reads Compressed JSON
- Calls DeepSeek API for analysis
- note: change call_llm function based on model
- Writes summary, score, and follow-ups back to Airtable

### 4. Shortlisting
- `auto_shortlist.py` evaluates predefined rules
- Creates Shortlisted Leads record if criteria met
- Updates Shortlist Status in Applicants table

### 5. Decompression (Optional)
- `decompress_json.py` reads Compressed JSON
- Restores data to normalized tables
- Useful for bulk edits or data migration

## Key Design Decisions

### Why JSON Compression?
- **Simplicity**: Single field to read/write for complete applicant snapshot
- **Portability**: Easy to export, share, or backup
- **API Efficiency**: Fewer API calls than reading multiple linked tables
- **LLM Integration**: Single JSON input for AI evaluation

### Why Multiple Tables?
- **Normalization**: Prevents data duplication (especially for work experience)
- **User Experience**: Forms focus on specific data categories
- **Data Integrity**: Linked records ensure referential integrity

### Why Python Scripts?
- **Flexibility**: Easy to modify rules, add features, or integrate new services
- **Local Execution**: No need for Airtable automation limits
- **Version Control**: Scripts can be tracked in Git
- **Testing**: Can test logic independently of Airtable

### Why LLM Integration?
- **Quality Assessment**: Automated qualitative analysis
- **Consistency**: Same evaluation criteria for all applicants
- **Scalability**: Handles high volume without manual review
- **Enrichment**: Identifies data gaps and suggests improvements

## Security Considerations

1. **API Keys**: Stored in `.env` file (not committed to Git)
2. **Token Limits**: Budget guardrails in LLM calls (2000 tokens max)
3. **Retry Logic**: Exponential backoff prevents API abuse
4. **Error Handling**: Graceful failures that don't corrupt data

## Scalability

- **Batch Processing**: Scripts can process multiple applicants
- **Incremental Updates**: Only re-evaluate when data changes
- **Caching**: Compressed JSON acts as cache to reduce API calls
- **Parallel Processing**: Can run multiple script instances safely

## Extensibility

### Adding New Shortlist Criteria
Edit `shortlist_rules.py` and add evaluation function:

```python
def evaluate_new_criterion(data):
    # Your logic here
    return passed, reason
```

### Customizing LLM Analysis
Edit `llm_prompt.txt` to change evaluation criteria or add new outputs.

### Adding New Fields
1. Add field to Airtable table
2. Update compression script to include new field
3. Update decompression script to handle new field
4. Update shortlist rules if field affects criteria

## Performance Characteristics

- **Compression**: ~1-2 seconds per applicant
- **LLM Evaluation**: ~5-10 seconds per applicant (depends on API)
- **Shortlisting**: <1 second per applicant
- **Decompression**: ~1-2 seconds per applicant

## Error Handling

Each script includes comprehensive error handling:
- **Missing Data**: Graceful handling of empty fields
- **API Failures**: Retry logic with exponential backoff
- **Invalid JSON**: Validation and parsing error recovery
- **Network Issues**: Timeouts and retries

## Testing

The system can be tested incrementally:
1. Test compression with sample data
2. Verify JSON structure manually
3. Test decompression to ensure round-trip works
4. Run shortlist rules against known cases
5. Test LLM integration with sample applicant

## Future Enhancements

Potential improvements:
- Webhook integration for real-time updates
- Dashboard for monitoring pipeline status
- Multi-LLM support (DeepSeek, OpenAI, Anthropic, etc.)
- A/B testing of shortlist criteria
- Export to external systems (CRM, ATS, etc.)
