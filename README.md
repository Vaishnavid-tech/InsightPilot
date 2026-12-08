# InsightPilot: AI-Powered Business Intelligence Assistant for Sales Analytics

InsightPilot turns a raw e-commerce dataset into answers. It cleans the data, stores it in MySQL, shows it in a Power BI dashboard and a Streamlit app, and lets a business user ask questions in plain English. The AI turns each question into a SQL query, and a safety check makes sure only read-only queries can run.

**Dataset:** [Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (9 CSV files, orders from 2016 to 2018). Amounts are in Brazilian Reais (R$).

## Key findings (delivered orders)
- **Total revenue:** R$ 13.22M from **96,478** delivered orders. Average order value is **R$ 137.04**.
- **Revenue grew steadily** from Jan 2017 and peaked in **Nov 2017** (the Black Friday month), then stayed around R$ 0.8M to 1.0M a month through Aug 2018.
- **Top states:** SP (R$ 5.07M), RJ (R$ 1.76M) and MG (R$ 1.55M) lead by revenue.
- **Top categories:** health_beauty, watches_gifts and bed_bath_table.
- **Late deliveries:** 6.77% of orders arrive after the estimated date. Alagoas (AL) has the highest late rate at about 21%, but it has fewer than 500 orders. Among states with at least 500 orders, Maranhao (MA) is the worst at 17.4%.
- **Late delivery hurts reviews:** the average review score is **4.29 for on-time orders but only 2.27 for late orders**.

## Screenshots
### Power BI: Sales Overview
![Sales Overview](images/01_sales_overview.png)

### Power BI: Delivery Performance
![Delivery Performance](images/02_delivery_performance.png)

### Streamlit dashboard
![Streamlit dashboard](images/03_streamlit_dashboard.png)

### Ask questions in plain English
The AI writes the SQL, and the app shows both the SQL and the result.

![AI question](images/04_ai_question.png)

### Safety: write queries are blocked
![Blocked delete](images/05_blocked_delete.png)

## How it works
```
CSV files -> Pandas cleaning -> MySQL -> Power BI dashboards
                                    |
                                    +--> Streamlit app --> Gemini (question to SQL) --> safety check --> result
```

1. **Clean:** Pandas converts date columns, fixes spelling and blank product categories, and keeps zip codes as text.
2. **Store:** the cleaned tables are loaded into MySQL with SQLAlchemy.
3. **Analyse:** SQL queries (joins, aggregations, CASE, HAVING) are saved in the `sql` folder.
4. **Visualise:** Power BI uses DAX measures (Total Revenue, Total Orders, Average Order Value, Late Delivery %, Avg Review Score).
5. **Ask:** the Streamlit app sends the question and a description of the tables to Gemini, which returns one SQL query.

## Business rules
- **Revenue** = sum of item price for **delivered** orders. Freight is excluded.
- **Late order** = delivered date is after the estimated delivery date (compared by date).

## Safety: three layers
1. The prompt tells the AI to write one `SELECT` query only.
2. A code check blocks anything that doesn't start with `SELECT` or that contains words like `DELETE`, `DROP` or `UPDATE`.
3. The app connects with a **read-only MySQL user** that has `SELECT` permission only, so even a bad query could not change data.

## Tech stack
Python, Pandas, NumPy, SQLAlchemy, MySQL, Power BI, Streamlit, Google Gemini API, VS Code, Git/GitHub.

## Project structure
```
InsightPilot/
  app/         Streamlit app and AI code (app.py, ai_sql.py)
  notebooks/   data exploration, cleaning and loading scripts
  sql/         analysis queries with interview notes
  images/      screenshots
```

## Run it yourself
1. Download the dataset from Kaggle and put the CSV files in `data/raw`.
2. Install packages: `pip install -r requirements.txt`
3. 3. Run the scripts in the `notebooks` folder in order (01 to 04) to clean the data and load it into a MySQL database named `insightpilot`.
4. Create a read-only MySQL user:
   ```sql
   CREATE USER 'insightpilot_ro'@'localhost' IDENTIFIED BY 'your_password';
   GRANT SELECT ON insightpilot.* TO 'insightpilot_ro'@'localhost';
   ```
5. Create a `.env` file with your own key: `GEMINI_API_KEY=your_key` and `GEMINI_MODEL=gemini-3.5-flash-lite`
6. Start the app: `streamlit run app/app.py`

## Limitations
- The dataset has **no cost data**, so the project reports revenue, not profit.
- The data is historical (2016 to 2018).
- The AI can misread a business definition. Writing the rules into the prompt fixed this for "late orders", but answers should still be checked.
- On the free Gemini tier, Google may use the prompts to improve its products. Use a paid tier for private company data.

## Author
Vaishnavi, data analyst, Bengaluru. [GitHub](https://github.com/Vaishnavid-tech)