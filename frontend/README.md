# Frontend Details

## Frontend Overview
This frontend provides a simple web user interface built with Vanilla JavaScript, HTML, and CSS. It connects to the FastAPI backend so users can select a client and billing month, generate Excel invoices, view past invoice history, and download generated `.xlsx` files directly from their browser instead of using the CLI.

## Understanding the frontend
The frontend includes 4 files: index.html, style.css, client.js, and main.js.
- ***index.html*** contains the main structure and layout of the web page, including the client dropdown, billing month picker, generate button, status notifications, and the invoice history table.
- ***style.css*** contains all the styling rules for the page layout, form inputs, buttons, status banners, and invoice history table.
- ***client.js*** handles all HTTP requests (`fetch`) to the FastAPI backend (`http://127.0.0.1:8000`), including loading clients, fetching invoice history, triggering invoice generation, and building `.xlsx` download links.
- ***main.js*** connects the HTML elements in `index.html` to the API functions in `client.js`, handling form submissions, updating the UI dynamically, and displaying success or error messages.

## How to run the frontend
### Prerequisites
- The **backend server must be running** first at `http://127.0.0.1:8000` (see the Backend Details section above).
- You need **Python 3** installed (to run a simple local HTTP server) or the **Live Server** extension in VS Code.

### Installation
No extra packages or `npm` dependencies need to be installed since the frontend uses plain Vanilla JavaScript, HTML, and CSS.

### Running frontend
1. Open a **new terminal window** (keep the backend running in your first terminal) and navigate to your `frontend` folder using <code>cd frontend</code>
2. Start a local web server:
   - On mac <code>python3 -m http.server 5500</code>
   - On windows <code>python -m http.server 5500</code>
3. Open a web browser and go to: <code>http://localhost:5500</code>

Note:
- Do not open `index.html` by double-clicking the file directly (`file://`), as modern browsers block JavaScript module imports (`type="module"`) unless served over `http://`.
