from abc import ABC, abstractmethod
from datetime import datetime

from app.models.accounts import utcnow
from app.models.orders import Order, Payment
from app.models.settings import ShopSettings


class PaymentProvider(ABC):
    """Abstract payment integration layer (C7, O6)."""

    @abstractmethod
    def initiate_payment(self, order: Order, payment: Payment, settings: ShopSettings) -> dict:
        """Return payment status update and customer instructions."""

    @abstractmethod
    def confirm_payment(self, payment: Payment) -> None:
        """Mark a payment as received."""

    @abstractmethod
    def cancel_payment(self, payment: Payment) -> None:
        """Cancel an unpaid payment."""


class ManualPaymentProvider(PaymentProvider):
    """Prototype implementation: manual bank transfer verification & COD."""

    def initiate_payment(self, order: Order, payment: Payment, settings: ShopSettings) -> dict:
        if payment.method == "bank_transfer":
            payment.status = "Awaiting Payment"
            payment.transfer_reference = f"TT-{order.order_code}"
            return {
                "method": "bank_transfer",
                "status": payment.status,
                "transfer_reference": payment.transfer_reference,
                "amount": payment.amount,
                "payment_deadline": order.payment_deadline,
                "bank_name": settings.bank_name,
                "bank_account_number": settings.bank_account_number,
                "bank_account_holder": settings.bank_account_holder,
            }
        payment.status = "Pay on Delivery"
        payment.transfer_reference = None
        return {
            "method": "cod",
            "status": payment.status,
            "amount": payment.amount,
            "message": "Pay when you receive your order.",
        }

    def confirm_payment(self, payment: Payment) -> None:
        payment.status = "Paid"
        payment.paid_at = utcnow()

    def cancel_payment(self, payment: Payment) -> None:
        payment.status = "Cancelled"


def get_payment_provider(provider_name: str) -> PaymentProvider:
    # Future payment gateways (e.g., vnpay, momo) plug in here without changing core order flow.
    return ManualPaymentProvider()
