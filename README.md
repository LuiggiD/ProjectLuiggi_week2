HOW TO USE:

-> movements > management > commands > setup_test_data : Use to generate N number of reports (generates id, income, expenses, geolocation, category, amount) [uv run manage.py setup_test_data N (this module only accept between 1 to 1.000.000 reports for use this use balks in packets of 50.000)]

                                     > user_try: Use for generate reports manually (add category, add movements, income, expense, autogeolocation) [uv run manage.py user_try]

                                     > generate_reports: Use for generate a terminal format for show incomes/expenses monthly, daily, etc.

🖥️ Luiggi Project - Financial Management System
An integrated Django/PostGIS command-line application designed for precise expense tracking, smart geolocation, and secure data entry.

🚀 Key Features
Interactive CLI: Built with questionary for a smooth, menu-driven user experience.

Smart Geolocation: Automatically detects your location via IP address using geocoder and assigns the correct timezone with timezonefinder.

PostGIS Integration: Saves precise geographic coordinates as Point objects in a PostgreSQL database.

Automated Sign Handling: Intelligently assigns negative values to "Expenses" and positive values to "Income" based on the category type.

🛡️ Security & Validations
This system implements Defense in Depth to ensure data integrity and protect against malicious inputs:

SQL Injection Protection: Uses Regular Expressions (Regex) to sanitize inputs before they reach the database.

Categories: Only letters and spaces are allowed. Symbols like ;, --, or /// are blocked.

Amounts: Only strictly positive numeric values (integers or decimals) are accepted. Symbols or letters in amount fields trigger a security alert.

Date Integrity: Validates that all dates follow the YYYY-MM-DD format and are real, existing calendar dates.

Geographic Bounds: Filters out invalid coordinates (e.g., [0.0, 0.0]) and prevents data entry for non-land locations like Antarctica.

🛠️ Installation & Setup
Environment: Ensure you have uv installed for fast dependency management.

Database: You must have a PostgreSQL instance with the PostGIS extension enabled.

Configuration: Create a .env file with your database credentials (DB_NAME, DB_USER, DB_PASS, etc.).

Sync Dependencies:

Bash
uv sync
Run Migrations:

Bash
uv run python manage.py migrate
📖 How to Use
To launch the Control Center, run:

Bash
uv run python manage.py user_entry
Menu Options:
Add Movement: Records a new transaction. It will ask for category, amount, date, and location.

Add Category: Create new "Income" or "Expense" types with built-in character protection.

List Categories: View all registered categories sorted by type.

View Expense Reports: Generates automated summaries including Expenses by Category and Monthly Peak Expenses.