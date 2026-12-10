"""Checkout: turning a cart into an invoice, and reading invoices back."""

import pytest


@pytest.fixture(scope="module")
def address(api):
    """The application validates billing addresses against its own address service, so we use
    an address that it returns itself."""
    data = api.get("/postcode-lookup", params={"country": "NL", "postcode": "1012LG", "house_number": "1"},
                   token=None).json()
    return {
        "billing_street": f"{data['street']} {data['house_number']}",
        "billing_city": data["city"],
        "billing_state": data["state"],
        "billing_country": "NL",
        "billing_postal_code": data["postcode"],
    }


def make_cart(api, product, quantity):
    cart_id = api.post("/carts", token=None).json()["id"]
    api.post(f"/carts/{cart_id}", json={"product_id": product["id"], "quantity": quantity}, token=None)
    return cart_id


def invoice_body(address, cart_id, method="cash-on-delivery", details=None):
    return {**address, "payment_method": method, "payment_details": details or {}, "cart_id": cart_id}


@pytest.fixture(scope="module")
def product(api):
    return api.get("/products", token=None).json()["data"][0]


@pytest.fixture(scope="module")
def placed_order(api, user_a, address, product):
    """One real order by user A, shared by the read-only checks below (keeps writes low)."""
    cart_id = make_cart(api, product, 2)
    response = api.post("/invoices", json=invoice_body(address, cart_id), token=user_a["token"])
    assert response.status_code == 201, response.text
    return {"invoice": response.json(), "cart_id": cart_id, "product": product, "quantity": 2}


@pytest.mark.api
def test_checkout_requires_login(api, address, product):
    cart_id = make_cart(api, product, 1)
    assert api.post("/invoices", json=invoice_body(address, cart_id), token=None).status_code == 401


@pytest.mark.api
def test_invoice_total_is_unit_price_times_quantity(placed_order):
    invoice, product = placed_order["invoice"], placed_order["product"]
    expected = round(product["price"] * placed_order["quantity"], 2)
    assert invoice["subtotal"] == pytest.approx(expected, abs=0.01)
    assert invoice["total"] == pytest.approx(expected, abs=0.01)


@pytest.mark.api
def test_invoice_has_a_number_and_belongs_to_the_buyer(placed_order, user_a):
    invoice = placed_order["invoice"]
    assert invoice["invoice_number"].startswith("INV-")
    assert invoice["user_id"] == user_a["id"]


@pytest.mark.api
def test_new_invoice_awaits_fulfilment_and_lists_its_lines(api, placed_order, user_a):
    detail = api.get(f"/invoices/{placed_order['invoice']['id']}", token=user_a["token"])
    assert detail.status_code == 200
    body = detail.json()
    assert body["status"] == "AWAITING_FULFILLMENT"
    assert len(body["invoicelines"]) == 1
    line = body["invoicelines"][0]
    assert line["product_id"] == placed_order["product"]["id"]
    assert line["quantity"] == placed_order["quantity"]
    assert line["unit_price"] == placed_order["product"]["price"]


@pytest.mark.api
def test_invoice_appears_in_the_buyers_invoice_list(api, placed_order, user_a):
    listing = api.get("/invoices", token=user_a["token"]).json()
    assert placed_order["invoice"]["id"] in [i["id"] for i in listing["data"]]


@pytest.mark.api
def test_billing_address_is_stored_as_entered(placed_order, address):
    invoice = placed_order["invoice"]
    for field, value in address.items():
        assert invoice[field] == value


@pytest.mark.api
def test_address_that_does_not_exist_is_rejected(api, user_b, address, product):
    cart_id = make_cart(api, product, 1)
    bad = {**address, "billing_city": "Nowhereville", "billing_postal_code": "00000"}
    response = api.post("/invoices", json=invoice_body(bad, cart_id), token=user_b["token"])
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.parametrize("missing", ["billing_street", "billing_city", "billing_country", "payment_method", "cart_id"])
def test_required_checkout_fields(api, user_b, address, product, missing):
    cart_id = make_cart(api, product, 1)
    body = invoice_body(address, cart_id)
    del body[missing]
    response = api.post("/invoices", json=body, token=user_b["token"])
    assert response.status_code == 422
    assert missing in response.json()


@pytest.mark.api
def test_unknown_payment_method_is_rejected(api, user_b, address, product):
    cart_id = make_cart(api, product, 1)
    body = invoice_body(address, cart_id, method="bitcoin")
    assert api.post("/invoices", json=body, token=user_b["token"]).status_code == 422


@pytest.mark.api
def test_credit_card_payment_needs_card_details(api):
    response = api.post("/payment/check", json={"payment_method": "credit-card", "payment_details": {}},
                        token=None)
    assert response.status_code == 422
    assert "credit_card_number" in str(response.json()["errors"])


@pytest.mark.api
def test_cash_on_delivery_needs_no_details(api):
    response = api.post("/payment/check", json={"payment_method": "cash-on-delivery", "payment_details": {}},
                        token=None)
    assert response.status_code == 200


@pytest.mark.api
@pytest.mark.xfail(
    reason="BUG-002: the same cart can be turned into a second invoice (duplicate order)",
    strict=False,
)
def test_a_cart_cannot_be_invoiced_twice(api, placed_order, user_a, address):
    second = api.post("/invoices", json=invoice_body(address, placed_order["cart_id"]), token=user_a["token"])
    assert second.status_code >= 400, "the same cart produced a second invoice"
