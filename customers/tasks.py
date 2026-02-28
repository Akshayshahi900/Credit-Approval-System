import pandas as pd
from celery import shared_task
from .models import Customer

@shared_task
def ingest_customers():
    df = pd.read_excel("customer_data.xlsx")

    # Normalize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    for _, row in df.iterrows():
        Customer.objects.update_or_create(
            customer_id=int(row["customer_id"]),
            defaults={
                "first_name": row["first_name"],
                "last_name": row["last_name"],
                "age": int(row["age"]),
                "phone_number": str(row["phone_number"]),
                "monthly_salary": int(row["monthly_salary"]),
                "approved_limit": int(row["approved_limit"]),
                "current_debt": 0.0,  # not in excel
            }
        )

    return "Customers ingested successfully"
