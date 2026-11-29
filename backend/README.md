# Backend Details

## Backend Overview
This backend works independently from the frontend and allows users to use the uploaded timesheet and clients files to generate invoices for the appropriate months.

## Understanding the backend
The backend includes 6 components: data/, invoices/, src/, templates/, README.md, and requirements.txt.
- <code>data/</code> contains
    - ***invoice_history.csv*** contains data that is on the UI. It contains a history of all the past invoices generated. To reset all invoices, just delete this file (it will be recreated automatically) or delete everything except the top header row.
    - ***clients.json*** is a JSON file of all the clients the invoices are pulled from. Some client data includes: the name of the client, email, address, the rate at which you are paid with that client, the tax rate, which is relevant to where the client is located, etc.
    - ***timesheet.csv*** includes data relating to the work done for the corresponding company. It includes the date the work was done, the client ID, the task completed, and the time it took to get it done.

- <code>invoices/</code> contains
    - A list of all the downloaded invoices as .xlsx files which can be opened in Excel, Google Sheets, or Numbers (on a Mac). Stores all generated invoices either from the CLI or the UI.

- <code>src/</code> contains
    - The ***api.py*** file contains the connection between the Python invoice generation logic and the frontend
    - The ***cli.py*** file provides the command-line interface so users can generate Excel invoices directly from the terminal instead of using the web UI.
    - The ***data_loader.py*** file has all the logic for loading the timesheets and clients and accounts for errors in user input and invalid data
    - The ***invoice_manager.py*** file generates sequential invoice IDs and calculates the issue and due dates for each invoice. It also logs the invoice in invoice_history.csv as a row with minimal invoice details.
    - The ***template_engine.py*** file reads the templates/invoice_template.xlsx file, populates it with client and timesheet data, and saves it into invoices/ as an .xlsx file.

- <code>templates/</code> contains
    - The ***invoice_template.xlsx*** file is the current base Excel layout used to style every invoice. User can then make changes to invoice_template.xlsx in Excel if need be.

- <code>README.md</code> is this current file

- <code>requirements.txt</code> contains a list of all the required software (packages and libraries) to install to be able to run the backend


## How to run the backend
### Prerequisites
You need to be running <code>Python 3.10</code> or newer versions and Pip, which comes with Python.

### Installation
1. Navigate to your backend folder in your terminal
2. Create your Python virtual environment: 
    - On Mac <code>python3 -m venv venv</code>
    - On Windows <code>python -m venv venv</code>
3. Activate your virtual environment
    - On Mac <code>source venv/bin/activate</code>
    - On Windows <code>venv\Scripts\activate</code>
4. Run the requirements.txt file to install all the dependencies <code>pip install -r requirements.txt</code>
<br>Note: All of these commands should be run in the backend folder

### Running backend
Still in your backend folder, run this command to run the backend <code>uvicorn src.api:app --reload</code>
Local url where backend server receives requests: <code>http://127.0.0.1:8000</code>

### Running CLI version of the backend
Run these commands on your terminal and watch how your invoice_history.csv and your invoices/ changes with these new added invoices.
python -m src.cli --client CL-001 --month 2026-11 <br>
python -m src.cli --client CL-002 --month 2026-10 <br>
Note:<br>
- CL-00X where this is the added client in the clients.json file
- 2026-XX where this is an available timesheet year and month for that specific client on timesheet.csv
- More details on how to run the CLI commands can be found in cli.py file


