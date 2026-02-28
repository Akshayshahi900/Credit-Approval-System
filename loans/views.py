from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from customers.models import Customer
from loans.serializers import CheckEligibilitySerializer
from loans.services import (
    calculate_credit_score,
    calculate_emi,
    get_interest_rate_by_score,
    exceeds_emi_limit,
)
from loans.models import Loan
from datetime import date
from dateutil.relativedelta import relativedelta
from loans.models import Loan
class CheckEligibilityView(APIView):
    def post(self, request):
        serializer = CheckEligibilitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        customer = Customer.objects.get(customer_id=data["customer_id"])

        score = calculate_credit_score(customer)

        approval = False
        corrected_interest = data["interest_rate"]

        slab_rate = get_interest_rate_by_score(score)

        if slab_rate is None:
            return Response({
                "customer_id": customer.customer_id,
                "approval": False,
                "interest_rate": data["interest_rate"],
                "corrected_interest_rate": None,
                "tenure": data["tenure"],
                "monthly_installment": None
            })

        if slab_rate > data["interest_rate"]:
            corrected_interest = slab_rate

        emi = calculate_emi(
            data["loan_amount"],
            corrected_interest,
            data["tenure"]
        )

        if not exceeds_emi_limit(customer, emi):
            approval = True

        return Response({
            "customer_id": customer.customer_id,
            "approval": approval,
            "interest_rate": data["interest_rate"],
            "corrected_interest_rate": corrected_interest,
            "tenure": data["tenure"],
            "monthly_installment": emi
        }, status=status.HTTP_200_OK)



class CreateLoanView(APIView):
    def post(self, request):
        serializer = CreateLoanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        customer = Customer.objects.get(customer_id=data["customer_id"])

        score = calculate_credit_score(customer)
        slab_rate = get_interest_rate_by_score(score)

        if slab_rate is None:
            return Response({
                "loan_id": None,
                "customer_id": customer.customer_id,
                "loan_approved": False,
                "message": "Credit score too low",
                "monthly_installment": None
            })

        interest = max(data["interest_rate"], slab_rate)
        emi = calculate_emi(data["loan_amount"], interest, data["tenure"])

        if exceeds_emi_limit(customer, emi):
            return Response({
                "loan_id": None,
                "customer_id": customer.customer_id,
                "loan_approved": False,
                "message": "EMI exceeds 50% of monthly salary",
                "monthly_installment": None
            })

        loan = Loan.objects.create(
            customer=customer,
            loan_amount=data["loan_amount"],
            interest_rate=interest,
            tenure=data["tenure"],
            monthly_installment=emi,
            emis_paid_on_time=0,
            start_date=date.today(),
            end_date=date.today() + relativedelta(months=data["tenure"]),
        )

        customer.current_debt += data["loan_amount"]
        customer.save()

        return Response({
            "loan_id": loan.loan_id,
            "customer_id": customer.customer_id,
            "loan_approved": True,
            "message": "Loan approved",
            "monthly_installment": emi
        })


class ViewLoanView(APIView):
    def get(self, request, loan_id):
        try:
            loan = Loan.objects.get(loan_id=loan_id)
        except Loan.DoesNotExist:
            return Response(
                {"error": "Loan not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        customer = loan.customer

        return Response({
            "loan_id": loan.loan_id,
            "customer": {
                "id": customer.customer_id,
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "phone_number": customer.phone_number,
                "age": customer.age,
            },
            "loan_amount": loan.loan_amount,
            "interest_rate": loan.interest_rate,
            "monthly_installment": loan.monthly_installment,
            "tenure": loan.tenure,
        })
class ViewLoansByCustomerView(APIView):
    def get(self, request, customer_id):
        loans = Loan.objects.filter(customer__customer_id=customer_id)

        return Response([
            {
                "loan_id": loan.loan_id,
                "loan_amount": loan.loan_amount,
                "interest_rate": loan.interest_rate,
                "monthly_installment": loan.monthly_installment,
                "repayments_left": loan.tenure - loan.emis_paid_on_time,
            }
            for loan in loans
        ])
