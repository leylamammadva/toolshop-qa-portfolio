"""Shopping helpers shared by the API and security suites."""

from __future__ import annotations

from .api import Api


def billing_address(api: Api) -> dict:
    """A billing address the application accepts. It validates addresses against its own
    address service, so we ask that service for one."""
    data = api.get("/postcode-lookup",
                   params={"country": "NL", "postcode": "1012LG", "house_number": "1"}, token=None).json()
    return {
        "billing_street": f"{data['street']} {data['house_number']}",
        "billing_city": data["city"],
        "billing_state": data["state"],
        "billing_country": "NL",
        "billing_postal_code": data["postcode"],
    }


def first_product(api: Api) -> dict:
    return api.get("/products", token=None).json()["data"][0]


def make_cart(api: Api, product: dict, quantity: int = 1) -> str:
    cart_id = api.post("/carts", token=None).json()["id"]
    api.post(f"/carts/{cart_id}", json={"product_id": product["id"], "quantity": quantity}, token=None)
    return cart_id


def place_order(api: Api, user: dict, quantity: int = 1) -> dict:
    """Create a cart and an invoice for `user`. Returns the invoice."""
    product = first_product(api)
    body = {**billing_address(api), "payment_method": "cash-on-delivery", "payment_details": {},
            "cart_id": make_cart(api, product, quantity)}
    response = api.post("/invoices", json=body, token=user["token"])
    assert response.status_code == 201, response.text
    return response.json()
