import requests               # HTTP requests
import base64                 # for encoding API credentials                  # JSON parsing
import os
import json
from dotenv import load_dotenv
load_dotenv()

# get the Jira email to test if vars are loaded correctly
key = os.environ.get('JIRA_EMAIL')
print(f"JIRA_EMAIL: {key}")

# Jira configuration
JIRA_DOMAIN     = os.environ.get('JIRA_URL')  
JIRA_EMAIL      = os.environ.get('JIRA_EMAIL')  
JIRA_API_TOKEN  = os.environ.get('JIRA_API_TOKEN')              
START_DATE = os.environ.get('START_DATE')  
END_DATE = os.environ.get('END_DATE')  
PROJECT_KEY     = 'CSD'                          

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
    print(response.json())
    response.raise_for_status()
    data = response.json()

    issues = data.get("issues", [])
    # print(f"Fetched {len(issues)} issues")
    all_issues.extend(issues)

    # Jira returns a nextPageToken if there are more pages
    next_page_token = data.get("nextPageToken")
    if not next_page_token:
        break

print(f"Total issues retrieved: {len(all_issues)}")

# Save fetched tickets to JSON
with open('issues_jira.json', 'w') as f:
    json.dump(all_issues, f, indent=4)
