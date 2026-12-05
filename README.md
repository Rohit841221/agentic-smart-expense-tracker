# Agentic Smart Expense Tracker

A full-stack personal expense tracker built with **FastAPI**, **MySQL**, **Streamlit**, and **Google Gemini API**. 

Along with manual expense logging and category-wise analytics, this app includes an AI assistant powered by Gemini tool calling that can save new expenses to MySQL via text or voice commands and answer questions about your spending.

## Features

- **Full-Stack Persistence:** FastAPI REST backend connected to a local MySQL database.
- **AI Expense Assistant:** Uses Gemini (`gemini-3.5-flash-lite`) with function calling to log expenses directly into MySQL from natural language (English/Hindi/Hinglish) and answer spending queries.
- **Voice Input:** Built-in Streamlit audio recorder to log expenses or ask questions by speaking.
- **Analytics Dashboard:** Live total spending metrics, transaction history table, and category-wise bar chart using Pandas.

## Tech Stack

- **Backend:** FastAPI, Uvicorn, Pydantic
- **Frontend:** Streamlit, Pandas
- **Database:** MySQL (`mysql-connector-python`)
- **AI:** Google GenAI SDK (`google-genai`)

## Setup & Installation

### 1. Clone the repo
```bash
git clone https://github.com
cd agentic-smart-expense-tracker
```

### 2. Setup MySQL Database
Run the following SQL in MySQL Workbench:
```sql
CREATE DATABASE IF NOT EXISTS smart_expense_db;
USE smart_expense_db;

CREATE TABLE IF NOT EXISTS expenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    category VARCHAR(50) NOT NULL,
    expense_date DATE NOT NULL
);
```
Update your MySQL password in `backend.py`:
```python
password="YOUR_MYSQL_PASSWORD"
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
Start the FastAPI backend in one terminal:
```bash
uvicorn backend:app --port 8000
```

Start the Streamlit frontend in a second terminal:
```bash
streamlit run frontend.py --server.port 8505
```

Open `http://localhost:8505` in your browser and enter your Gemini API key to use the AI assistant.

## Author

**Rohit Kumar**  
GitHub: [@Rohit841221](https://github.com)
