## Jira Support Analytics Pipeline

This tool automates the extraction and clustering of historical Jira support tickets to identify support trends, classify root causes, and measure the Time to Resolution (TTR) impact.

It utilizes BERTopic for mathematical clustering and the Google GenAI API (Gemma/Gemini) to categorize and summarize the resulting themes.

### Prerequisites
Before running the tool, ensure the following software is installed on the machine:

* Python: Version 3.10 or higher.
* C/C++ Compiler: Required by certain Python machine learning dependencies during installation.
* Google GenAI API Key: Required for the LLM analysis. You can get one here: https://aistudio.google.com/api-keys

### Initial Setup
1. Create a Virtual Environment

It is highly recommended to run this project inside an isolated virtual environment. Open the terminal, navigate to the project directory, and run:

```
python -m venv venv 
```
2. Activate the Environment
    - Mac/Linux: source venv/bin/activate
    - Windows (Command Prompt): venv\Scripts\activate
    - Windows (PowerShell): venv\Scripts\Activate.ps1

3. Install Dependencies

Once the environment is activated, the required Python packages must be installed:

```
pip install -r requirements.txt
```

4. Configuration

A `.env` file must be created in the root directory to store secure credentials and date ranges.

    - Copy the provided template: `cp env.example .env`

    - Open .env and fill in:
        * Your Jira API credentials and domain.
        * The START_DATE and END_DATE variables to define the time period for the analysis.
        * Your GEMINI_API_KEY.

### How to Run the Analysis

##### Step 1: Prepare the Dataset
Fetch the data and format it for modeling using the following command:

```
python main.py 
```

**OR via VSCode Run(see image):**
![Run Main PY](./readme_imgs/run_main.png)

*What happens during execution?*

    - fetch_tickets.py is triggered automatically, downloading raw data into issues_jira.json.

    - create_dataset.py processes the JSON into a clean tickets.csv file.

**Success indicator:** Seeing both of these newly created files in your directory means the execution went well.

##### Step 2: Run the Model

The core clustering, LLM analysis, and visualization process is built into a Jupyter Notebook for interactive execution and visual feedback.

* Open the `ticket_clustering.ipynb` file.

    **NOTE:** You must set the notebook Kernel(Jupyter) to use your active virtual environment (venv) to avoid missing dependency errors.

    (If you do not have Jupyter installed, VS Code will prompt you to install it. Alternatively, you can install the required packages manually in your active terminal using: `pip install notebook ipykernel`)

    ![Kernel](./readme_imgs/kernel_venv.png)

* Click the "Run All" button at the top of the notebook to execute the pipeline.

    ![Run ALL](./readme_imgs/run_all_btn.png)

    **Note:** The clustering and LLM summarization process is highly resource-intensive. Depending on the dataset size (e.g., thousands of tickets) and local hardware capacity, execution can take anywhere from a few minutes to a few hours. 
    
    Please leave the notebook open and running until the final cell completes successfully.

    *What happens during execution?*

    **Cell 1-7 (Embeddings & Clustering):** Converts text into mathematical vectors and uses BERTopic to group similar tickets into macro-themes. Note: This is resource-intensive and may take a few minutes.

    **Cell 8 (LLM Analysis):** Sends representative tickets from each theme to the Google GenAI API to generate human-readable titles and assign root causes.

    **Cell 9-10 (Reporting & Visuals):** Calculates Time to Resolution (TTR), displays business metric charts inline, and generates a final dataset.

##### Step 3: Review the Results

    Once the final cell completes, you can view the charts directly inside the notebook.

    In the `reports` folder:
    * `master_ticket_analysis_report.csv`: The complete, ticket-by-ticket breakdown with assigned root causes and TTR.

    * `metric_1_tickets_per_cause.png`: Bar chart of ticket volume by root cause.

    * `metric_2_tickets_per_theme.png`: Bar chart of ticket volume by specific theme.

    * `metric_3_time_per_cause.png`: Bar chart showing average resolution time by root cause.

    * `metric_4_time_per_theme.png`: Bar chart showing average resolution time by theme.

#### Support

If any errors occur during execution (such as 404 NOT_FOUND for the Google API), verify that your API key has access to the specified model in the notebook (e.g., gemma-4-31b-it). 

Ensure your dataset contains enough tickets (800+) for healthy clustering. 