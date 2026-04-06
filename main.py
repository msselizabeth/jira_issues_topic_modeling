import requests
import base64
import os
import json
import pandas as pd
import copy
import re
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def fetch_tickets():
    print("Fetching tickets from Jira.")
    
    # Jira configuration
    JIRA_DOMAIN = os.environ.get('JIRA_URL')  
    JIRA_EMAIL = os.environ.get('JIRA_EMAIL')  
    print(f"JIRA EMAI: {JIRA_EMAIL}")
    JIRA_API_TOKEN = os.environ.get('JIRA_API_TOKEN')              
    START_DATE = os.environ.get('START_DATE')  
    END_DATE = os.environ.get('END_DATE')  
    PROJECT_KEY = 'CSD'                          

    # Jira authentication
    auth_str = f"{JIRA_EMAIL}:{JIRA_API_TOKEN}"
    auth_bytes = base64.b64encode(auth_str.encode('utf-8'))
    headers = {
        'Authorization': f'Basic {auth_bytes.decode()}',
        'Accept': 'application/json'
    }

   # Jira URL
    JQL = (f'project = {PROJECT_KEY}' +
    ' AND status IN (Closed, Solved)' + 
    ' AND type = "Support Ticket"' +
    ' AND "request type" IN ("5. Report Platform Issue (CSD)", "4. Report Connector Issue (CSD)", "7. Ask about Cyclr (CSD)", "1. General Support (CSD)")' +
    f' AND created >= {START_DATE}' +
    f' AND created <= {END_DATE}')
    url = (f"{JIRA_DOMAIN}/rest/api/3/search/jql?jql={JQL}&fields=summary, description,comment, created, customfield_10061, customfield_10002, issuelinks")

    # Check the final URL if you haven't recived the result.
    print(f"Final URL: {url}")

    # Pagination loop to fetch all issues
    all_issues = []
    params = {"maxResults": 100}  
    next_page_token = None

    while True:
        if next_page_token:
            params["nextPageToken"] = next_page_token
        else:
            params.pop("nextPageToken", None)  # make sure it’s not in the first call

        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()

        issues = data.get("issues", [])
        all_issues.extend(issues)

        # Jira returns a nextPageToken if there are more pages
        next_page_token = data.get("nextPageToken")
        if not next_page_token:
            break

        print(f"Total issues retrieved: {len(all_issues)}")

    # Save fetched tickets to JSON
    with open('issues_jira.json', 'w') as f:
        json.dump(all_issues, f, indent=4)
        
    print("Saved to issues_jira.json")

# -------------------------------------------------
#                    HELPERS
# -------------------------------------------------
def extract_adf_to_text(node, indent=0):
    """
    Recursively extracts and formats text from an Atlassian Document Format (ADF) JSON node.

    Args:
        node (dict or list): The current ADF node (can be the entire 'body' dict or a 'content' list).
        indent (int): Current list/indentation level (for ordered/bullet lists).

    Returns:
        str: The extracted and formatted text content.
    """
    if isinstance(node, list):
        # Handle content arrays (recursive step 1)
        return "".join(extract_adf_to_text(item, indent) for item in node)

    if not isinstance(node, dict):
        return ""

    node_type = node.get('type')
    content = node.get('content', [])
    text_parts = extract_adf_to_text(content, indent)

    # --- Formatting based on Node Type ---
    
    if node_type == 'text':
        # Base case: Apply marks (bold, italic, etc.) to plain text
        text = node.get('text', '')
        for mark in node.get('marks', []):
            if mark.get('type') == 'strong':
                text = f'**{text}**'
            elif mark.get('type') == 'em':
                text = f'*{text}*'
            # Add more mark types (e.g., 'code', 'link') as needed
        return text

    elif node_type == 'paragraph':
        # Paragraphs are block elements, add trailing newlines
        return f'{text_parts}\n\n'

    elif node_type == 'heading':
        # Headings: Add prefix and trailing newlines
        level = node.get('attrs', {}).get('level', 1)
        prefix = '#' * level
        return f'{prefix} {text_parts}\n\n'
    
    elif node_type in ['bulletList', 'orderedList']:
        # Lists: Increase indentation level and process content
        # Note: 'content' of a list is a list of 'listItem' nodes
        return extract_adf_to_text(content, indent + 1)
        
    elif node_type == 'listItem':
        # List items: Add appropriate bullet/number and indentation
        prefix = '  ' * indent
        if node.get('type') == 'bulletList':
            bullet = '* '
        else: # Ordered list is handled in the recursive call for 'listItem' parent
            bullet = f'{indent}. ' # This is a simple approximation
            
        # Strip newlines from list item content to keep it clean, then add one newline
        return f'{prefix}{bullet}{text_parts.strip()}\n'

    elif node_type == 'hardBreak':
        return '\n'

    elif node_type == 'codeBlock':
        # Code block: Preserve content as-is inside fence
        language = node.get('attrs', {}).get('language', 'text')
        # Content of a codeBlock is usually a single paragraph, but we extract recursively anyway
        return f'``` {language}\n{text_parts.strip()}\n```\n\n'
    
    # Handle blockquote, decision, panel, mediaSingle, etc., as simply text
    # The default return below handles unknown nodes or containers
    return text_parts

# Call extract func if body exists
def get_full_adf_text(adf_body_dict):
    """Entry point for the universal ADF extractor."""
    if adf_body_dict:
        # Start the recursive extraction on the document's top-level content
        extracted_text = extract_adf_to_text(adf_body_dict)
        # Clean up excessive newlines and leading/trailing whitespace
        return extracted_text
    return ""

def remove_comments(comments):
    '''Remove Jira Automation comments'''
    # Edge case
    if comments == []:
        return []
    # remove Jira auto comments(by displayName)
    for idx, item in enumerate(comments):
        author = item.get("author").get("displayName")
        if author == 'Automation for Jira' or author == "Support Desk":
            del comments[idx]
            
    return comments

def clean_text(text: str) -> str:          
    """Clean individual text field"""
    signatures = ["The views expressed are personal and may not necessarily reflect those of Net Natives Ltd or any of the subsidiary businesses, unless explicitly stated otherwise. This email and any files transmitted with it are confidential and may contain privileged information. It is intended solely for the use of the individual or entity to whom they are addressed. If you are not the addressee it may be unlawful for you to read, copy, distribute, disclose or otherwise use the information in this e-mail. If you have received this email in error please notify the Administrator by telephone on the numbers provided. Lees House, Dyke Road, Brighton, BN1 3FE", 
                  "This electronic message may contain proprietary and confidential information of Verint Systems Inc., its affiliates and/or subsidiaries. The information is intended to be for the use of the individual(s) or entity(ies) named above. If you are not the intended recipient (or authorized to receive this e-mail for the intended recipient), you may not use, copy, disclose or distribute to anyone this message or any information contained in this message. If you have received this electronic message in error, please notify us by replying to this e-mail.", 
                  "The information contained in this e-mail message may be confidential and protected from disclosure. If you are not the intended recipient, any dissemination, distribution or copying is strictly prohibited. If you think that you have received this e-mail message in error, please notify the sender immediately by replying to this message and then delete it from your system.",
                  "Please let us know if you have any questions.",  "Please let me know if you have any questions.",  "Please let us know if you anything else comes up."
                  ]
    sorted_signatures = sorted(signatures, key=len, reverse=True)
    pattern = '|'.join(map(re.escape, sorted_signatures))
        
    # Remove signatures/common phrases
    text = re.sub(pattern, '', text, flags=re.MULTILINE)
    # URLs 
    text = re.sub(r'http\S+|www.\S+', '', text)
    # Emails
    text = re.sub(r'\S+@\S+', '', text)
    # Spec sighs
    # text = re.sub(r'[^a-zA-Z0-9\s.,!?-]', '', text)
    text = ' '.join(text.split())
    
    return text.strip()


# -------------------------------------------------
#                STEP 2: CREATE DATASET
# -------------------------------------------------
def create_dataset(all_issues):
    cleaned_issues = []  
    
    for i, issue in enumerate(all_issues):  
        fields = issue.get('fields')
    
        # Remove all Jira automation commets (no need of them)
        comments_all = remove_comments(fields.get('comment').get('comments'))
        
        # If no comments -> likely mistake or non useful info
        if len(comments_all) <= 0:
            continue
        
        comments_copy = copy.deepcopy(comments_all)
        comments_cleaned = []
    
        for item in comments_copy:
            item['body'] = get_full_adf_text(item.get('body'))
            comments_cleaned.append(clean_text(item['body']))


        # Description
        description_raw = fields.get('description', {})
        description_clean = clean_text(get_full_adf_text(description_raw))
    
        # Summary 
        summary_raw = fields.get('summary')
        summary = clean_text(fields.get('summary'))
        
        # Dates(created and resoled by provided Solution status)
        created = fields.get('created')
        resolved = fields.get('customfield_10061').get('completedCycles')[0].get('stopTime').get('jira')
        created_date = datetime.strptime(created, "%Y-%m-%dT%H:%M:%S.%f%z")
        resolved_date = datetime.strptime(resolved, "%Y-%m-%dT%H:%M:%S.%f%z")
        # Resolution time
        resolution = resolved_date - created_date
        sec = resolution.total_seconds()
        hours = sec / 3600
        resolution_time = hours / 24   # in days
    

        #  Partner
        try:
            # Try to grab the exact value you want
            company = fields.get('customfield_10002')[0].get('name')
        except (AttributeError, IndexError, TypeError):
            company = "Undefined"

        # Full text for the model
        full_text = f"{summary} {description_clean} {"".join(comments_cleaned)}"
    
        # ------------------------------------
        # Check issue links
        # ------------------------------------
        linked_issues = fields.get('issuelinks')
        related_types = set()
        collected_keys = []

        for item in linked_issues:
            issue_data = item.get('inwardIssue') or item.get('outwardIssue')
            
            if not issue_data:
                continue

            key = issue_data.get('key', '')
            issue_type_name = issue_data.get('fields', {}).get('issuetype', {}).get('name', '')
            
            if key:
                collected_keys.append(key)

            if key.startswith("CC"):
                if issue_type_name == 'New connector':
                    related_types.add("NEW connector or quote")
                elif issue_type_name == 'Connector amendment':
                    related_types.add("Connector amendment")
                else:
                    related_types.add("Connector issue")
                    
            elif key.startswith("CPS"):
                related_types.add("Platform issue")
            
            elif key.startswith("CPT"):
                related_types.add("Platform bug")
                
            elif key.startswith("CYS"):
                related_types.add("DevOps: SSL cert")
                
            elif key.startswith("PRS"):
                related_types.add("Feature request")

        linked_issues_related = ", ".join(related_types)

        # Collect cleaned data for saving
        cleaned_issues.append({
            "key": issue.get('key', ''),
            "summary": summary,
            "summary_raw":summary_raw,
            "description": description_clean,
            "description_raw": description_raw,
            "comments": comments_cleaned,
            "comments_raw": comments_all,
            "full_text": full_text,
            "linked_items": ", ".join(collected_keys),
            "linked_items_related": linked_issues_related,
            "partner": company,
            "created": created,
            "resolution": resolution,
            "resolution_time(days)": f"{resolution_time:.1f}"
        })

    print(f"Prepared {len(cleaned_issues)} documents for clustering.")

    if cleaned_issues:
        df_clean = pd.DataFrame(cleaned_issues)
        df_clean.to_csv("tickets.csv", index=False)
        print("Success! Saved cleaned data to tickets.csv")
    else:
        print("Warning: No cleaned issues found to save.")


# -------------------------------------------------
#                MAIN EXECUTION
# -------------------------------------------------
if __name__ == "__main__":
    # 1. Fetch data from Jira API
    raw_issues = fetch_tickets()
    
    # 2. Process data and generate CSV
    # Get JIRA issues
    with open('issues_jira.json', 'r') as f:
        raw_issues = json.load(f)
        
    if raw_issues:
        create_dataset(raw_issues)
        print("\nData preparation complete! You can now open model.ipynb.")
    else:
        print("\nFailed to fetch tickets. Process stopped.")