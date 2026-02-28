from datetime import date
from django.db.models import Sum
from customers.models import Customer
from loans.models import Loan
import math


def calculate_emi(principal, annual_rate, tenure_months):
    r = annual_rate / (12 * 100)
    emi = principal * r * math.pow(1 + r, tenure_months) / (math.pow(1 + r, tenure_months) - 1)
    return round(emi, 2)


def calculate_credit_score(customer: Customer):
    loans = Loan.objects.filter(customer=customer)

    # Rule 1: Total loan amount exceeds approved limit
    total_loan_amount = loans.aggregate(total=Sum("loan_amount"))["total"] or 0
    if total_loan_amount > customer.approved_limit:
        return 0

    score = 100

    # Rule 2: Past EMIs paid on time
    total_emis = loans.count() * 12
    emis_paid = loans.aggregate(total=Sum("emis_paid_on_time"))["total"] or 0
    if total_emis > 0:
        score -= (1 - emis_paid / total_emis) * 30

    # Rule 3: Number of loans taken
    score -= loans.count() * 5

    # Rule 4: Loan activity in current year
    current_year_loans = loans.filter(start_date__year=date.today().year).count()
    score -= current_year_loans * 10

    # Rule 5: Loan volume
    score -= (total_loan_amount / customer.approved_limit) * 20

    return max(0, min(100, int(score)))



def get_interest_rate_by_score(score):
    if score > 50:
        return 0
    elif 50 >= score > 30:
        return 12
    elif 30 >= score > 10:
        return 16
    else:
        return None


from django.db.models import Sum

def exceeds_emi_limit(customer, new_emi):
    existing_emi = (
        customer.loans.aggregate(total=Sum("monthly_installment"))["total"] or 0
    )
    return (existing_emi + new_emi) > (0.5 * customer.monthly_salary)
