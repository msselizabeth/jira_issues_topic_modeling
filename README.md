## git remote add origin & Trend Analyzer

This tool automates the extraction and clustering of historical Jira support tickets to identify broad support trends and root causes(using LLM). 

It utilizes BERTopic for clustering and a local Large Language Model (via Ollama) to summarize the resulting topics.

### Prerequisites
Before running the tool, ensure the following software is installed on the machine:

- **Python:** Version 3.13 or higher.

- **Ollama:** Required to run the local LLM for cluster summarization. (Ollama must be downloaded, installed, and running in the background).

- **C/C++ Compiler:** Required by certain Python machine learning dependencies during installation.

### Initial Setup
1. Create a Virtual Environment

It is highly recommended to run this project inside an isolated virtual environment. Open the terminal, navigate to the project directory, and run:

``` Bash
python -m venv venv 
```

2. Activate the Environment

- Mac/Linux: `source venv/bin/activate`

- Windows (Command Prompt): `venv\Scripts\activate`

- Windows (PowerShell): `venv\Scripts\Activate.ps1`

3. Install Dependencies
Once the environment is activated, the required Python packages must be installed:

``` Bash
pip install -r requirements.txt 
```

4. Configuration
A `.env` file must be created in the root directory to store secure credentials and date ranges.

Copy the provided template: `cp .env.sample .env`

Open `.env` in any text editor and fill in the Jira API credentials.

Set the `START_DATE` and `END_DATE` variables in this file to define the time period for the analysis.

### How to Run the Analysis

Thanks to the automated pipeline, the entire process (fetching data, formatting, and modeling) is executed with a single command.

Ensure the virtual environment is activated and Ollama is running, then execute:

``` Bash
python main.py 

```

*What happens during execution?*

* fetch_tickets.py is triggered automatically, downloading raw data into issues-jira.json.

* create_dataset.py processes the JSON into a clean tickets.csv file.


***Note:*** The clustering and LLM summarization process is highly resource-intensive. Depending on the dataset size (e.g., thousands of tickets) and local hardware capacity, execution can take anywhere from a few minutes to a few hours. Please leave the terminal open until the success message appears.

#### Support
If any errors occur during execution, or if the environment fails to build, please reach out to the maintainer for debugging assistance.