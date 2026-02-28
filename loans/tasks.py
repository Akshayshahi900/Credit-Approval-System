import pandas as pd
from celery import shared_task
from customers.models import Customer
from .models import Loan

@shared_task
def ingest_loans():
    df = pd.read_excel("loan_data.xlsx")

    # Normalize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    for _, row in df.iterrows():
        customer = Customer.objects.get(customer_id=int(row["customer_id"]))

        Loan.objects.update_or_create(
            loan_id=int(row["loan_id"]),
            defaults={
                "customer": customer,
                "loan_amount": float(row["loan_amount"]),
                "interest_rate": float(row["interest_rate"]),
                "tenure": int(row["tenure"]),
                "monthly_installment": float(row["monthly_payment"]),
                "emis_paid_on_time": int(row["emis_paid_on_time"]),
                "start_date": row["date_of_approval"],
                "end_date": row["end_date"],
            }
        )

    return "Loans ingested successfully"
