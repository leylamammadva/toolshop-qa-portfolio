"""Shopping cart. Carts are anonymous and identified by an id returned on creation."""

import pytest


@pytest.fixture
def product(api):
    return api.get("/products", token=None).json()["data"][0]


@pytest.fixture
def cart(api):
    response = api.post("/carts", token=None)
    assert response.status_code == 201, response.text
    cart_id = response.json()["id"]
    yield cart_id
    api.delete(f"/carts/{cart_id}", token=None)  # clean up our own cart


def items(api, cart_id):
    return api.get(f"/carts/{cart_id}", token=None).json()["cart_items"]


@pytest.mark.smoke
@pytest.mark.api
def test_a_cart_can_be_created(api):
    response = api.post("/carts", token=None)
    assert response.status_code == 201
    assert response.json()["id"]
    api.delete(f"/carts/{response.json()['id']}", token=None)


@pytest.mark.api
def test_a_new_cart_is_empty(api, cart):
    assert items(api, cart) == []


@pytest.mark.api
def test_adding_a_product_puts_it_in_the_cart(api, cart, product):
    response = api.post(f"/carts/{cart}", json={"product_id": product["id"], "quantity": 2}, token=None)
    assert response.status_code == 200
    contents = items(api, cart)
    assert len(contents) == 1
    assert contents[0]["product_id"] == product["id"] and contents[0]["quantity"] == 2


@pytest.mark.api
def test_adding_the_same_product_twice_adds_up_the_quantity(api, cart, product):
    for _ in range(2):
        api.post(f"/carts/{cart}", json={"product_id": product["id"], "quantity": 1}, token=None)
    contents = items(api, cart)
    assert len(contents) == 1, "the same product must stay one line"
    assert contents[0]["quantity"] == 2


@pytest.mark.api
def test_quantity_can_be_set_to_an_exact_value(api, cart, product):
    api.post(f"/carts/{cart}", json={"product_id": product["id"], "quantity": 2}, token=None)
    response = api.put(f"/carts/{cart}/product/quantity",
                       json={"product_id": product["id"], "quantity": 5}, token=None)
    assert response.status_code == 200
    assert items(api, cart)[0]["quantity"] == 5


@pytest.mark.api
def test_a_product_can_be_removed(api, cart, product):
    api.post(f"/carts/{cart}", json={"product_id": product["id"], "quantity": 1}, token=None)
    assert api.delete(f"/carts/{cart}/product/{product['id']}", token=None).status_code == 204
    assert items(api, cart) == []


@pytest.mark.api
def test_cart_shows_the_catalogue_price_of_each_product(api, cart, product):
    api.post(f"/carts/{cart}", json={"product_id": product["id"], "quantity": 1}, token=None)
    line = items(api, cart)[0]
    assert line["product"]["price"] == product["price"]


@pytest.mark.api
def test_deleted_cart_is_gone(api):
    cart_id = api.post("/carts", token=None).json()["id"]
    assert api.delete(f"/carts/{cart_id}", token=None).status_code == 204
    assert api.get(f"/carts/{cart_id}", token=None).status_code == 404


@pytest.mark.api
def test_unknown_cart_returns_404(api):
    assert api.get("/carts/DOES-NOT-EXIST", token=None).status_code == 404


@pytest.mark.api
@pytest.mark.parametrize("quantity", [0, -1, "abc", 1.5])
def test_invalid_quantities_are_rejected_and_the_cart_stays_empty(api, cart, product, quantity):
    response = api.post(f"/carts/{cart}", json={"product_id": product["id"], "quantity": quantity}, token=None)
    assert response.status_code >= 400
    assert items(api, cart) == []


@pytest.mark.api
def test_unknown_product_cannot_be_added(api, cart):
    response = api.post(f"/carts/{cart}", json={"product_id": "NOPE", "quantity": 1}, token=None)
    assert response.status_code >= 400
    assert items(api, cart) == []


@pytest.mark.api
@pytest.mark.parametrize("quantity", [0, -1, "abc"])
def test_invalid_quantity_returns_a_validation_error(api, cart, product, quantity):
    """With a JSON Accept header the API answers 422. (Without it some endpoints answer 404,
    so the client always sends Accept: application/json.)"""
    response = api.post(f"/carts/{cart}", json={"product_id": product["id"], "quantity": quantity}, token=None)
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.xfail(
    reason="BUG-008: without 'Accept: application/json' a validation error is reported as 404 'Resource not found'",
    strict=False,
)
def test_validation_error_is_not_reported_as_404_for_a_default_accept_header(api, cart, product):
    response = api.post(f"/carts/{cart}", json={"product_id": product["id"], "quantity": 0},
                        headers={"Accept": "*/*"}, token=None)
    assert response.status_code == 422, f"answered {response.status_code} {response.text[:60]!r}"
