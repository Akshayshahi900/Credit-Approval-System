🔥 **Awesome — final polish time.**
I’ll do **two things** clearly and cleanly:

1️⃣ Give you a **submission-ready `README.md`**
2️⃣ Answer **exactly** how and when ingestion runs (no confusion)

---

# 📘 README.md (COPY–PASTE THIS)

````md
# Credit Approval System (Backend Assignment)

This project implements a backend credit approval system using **Django**, **Django REST Framework**, **PostgreSQL**, **Docker**, **Celery**, and **Redis**.

It supports customer registration, loan eligibility checks, loan creation, loan viewing, and automatic data ingestion from Excel files.

---

## 🚀 Tech Stack

- Python 3.11
- Django 5.x
- Django REST Framework
- PostgreSQL
- Celery + Redis (background tasks)
- Docker & Docker Compose
- Pandas (Excel ingestion)

---

## 📂 Features Implemented

- Customer registration with approved credit limit calculation
- Loan eligibility check based on credit score & EMI rules
- Loan creation
- View single loan details
- View all loans of a customer
- Background ingestion of customer and loan data from Excel files
- Fully dockerized setup

---

## 🧠 Business Rules

- **Approved Limit** = `36 × Monthly Income`, rounded to nearest ₹1,00,000
- Loan eligibility depends on:
  - Credit score
  - Existing EMIs (must be ≤ 50% of monthly income)
- Credit score is calculated using:
  - Past loan repayment history
  - Number of loans
  - Credit utilization

---

## 🏗️ Project Setup (Run Locally)

### 1️⃣ Clone the repository
```bash
git clone <your-repo-url>
cd credit_approval_system
````

### 2️⃣ Start services

```bash
docker compose up --build
```

This starts:

* Django web server (port 8000)
* PostgreSQL database
* Redis
* Celery worker

---

## 🔄 Data Ingestion (IMPORTANT)

👉 **Customer and loan data ingestion runs automatically on startup.**

When `docker compose up` is executed:

* Celery worker starts
* Background tasks read:

  * `customer_data.xlsx`
  * `loan_data.xlsx`
* Data is inserted into the database automatically

❗ No manual command is required.

---

## 📡 API Endpoints

### 🔹 Register Customer

```http
POST /api/register/
```

### 🔹 Check Loan Eligibility

```http
POST /api/check-eligibility/
```

### 🔹 Create Loan

```http
POST /api/create-loan/
```

### 🔹 View Loan by Loan ID

```http
GET /api/view-loan/<loan_id>/
```

### 🔹 View All Loans of a Customer

```http
GET /api/view-loans/<customer_id>/
```

---

## 🧪 Sample Test (Register)

```bash
curl -X POST http://localhost:8000/api/register/ \
-H "Content-Type: application/json" \
-d '{
  "first_name": "Test",
  "last_name": "User",
  "age": 26,
  "monthly_income": 50000,
  "phone_number": "9999999999"
}'
```

---

## 🐳 Docker Notes

* Database data is persisted using Docker volumes
* To reset everything:

```bash
docker compose down -v
docker compose up --build
```
