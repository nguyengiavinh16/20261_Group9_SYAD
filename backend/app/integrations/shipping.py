from abc import ABC, abstractmethod
import secrets

from app.models.orders import Order


class ShippingProvider(ABC):
    """Abstract shipping integration layer (O8)."""

    @property
    @abstractmethod
    def is_api_enabled(self) -> bool:
        """Whether automatic shipment creation via carrier API is configured."""

    @abstractmethod
    def create_shipment(self, order: Order) -> tuple[str, str]:
        """Return (carrier, tracking_code) created via carrier API."""


class ManualShippingProvider(ShippingProvider):
    """Prototype implementation: owner enters carrier and tracking code manually."""

    @property
    def is_api_enabled(self) -> bool:
        return False

    def create_shipment(self, order: Order) -> tuple[str, str]:
        raise RuntimeError("Manual shipping provider requires entering carrier and tracking code manually.")


class CarrierApiStubProvider(ShippingProvider):
    """Simulated carrier API implementation for prototype testing when an API provider is selected."""

    def __init__(self, carrier_label: str) -> None:
        self._carrier_label = carrier_label

    @property
    def is_api_enabled(self) -> bool:
        return True

    def create_shipment(self, order: Order) -> tuple[str, str]:
        suffix = secrets.token_hex(4).upper()
        return self._carrier_label, f"{self._carrier_label}-{order.order_code}-{suffix}"


def get_shipping_provider(provider_name: str) -> ShippingProvider:
    normalized = (provider_name or "manual").strip().lower()
    if normalized == "ghn_api":
        return CarrierApiStubProvider("GHN")
    if normalized == "ghtk_api":
        return CarrierApiStubProvider("GHTK")
    return ManualShippingProvider()
