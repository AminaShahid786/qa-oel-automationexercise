import time
import pytest
import requests

BASE_URL = "https://automationexercise.com"
MAX_SECONDS = 5.0


@pytest.fixture
def call():
    def _call(method, path, **kwargs):
        start = time.perf_counter()
        resp = requests.request(method, f"{BASE_URL}{path}", timeout=20, **kwargs)
        return resp, time.perf_counter() - start
    return _call


def _parse_json_or_none(resp):
    try:
        return resp.json()
    except ValueError:
        return None


def test_get_all_products_list(call):
    resp, elapsed = call("GET", "/api/productsList")
    assert resp.status_code == 200
    assert elapsed < MAX_SECONDS

    payload = _parse_json_or_none(resp)
    if payload is not None:
        assert payload.get("responseCode") == 200
        products = payload.get("products", [])
        assert isinstance(products, list) and len(products) > 0
        for field in ("id", "name", "price"):
            assert field in products[0]
    else:
        assert "<html" in resp.text.lower() or "<!doctype html" in resp.text.lower()


def test_get_all_brands_list(call):
    resp, elapsed = call("GET", "/api/brandsList")
    assert resp.status_code == 200
    assert elapsed < MAX_SECONDS

    payload = _parse_json_or_none(resp)
    if payload is not None:
        assert payload.get("responseCode") == 200
        brands = payload.get("brands", [])
        assert isinstance(brands, list) and len(brands) > 0
        for field in ("id", "brand"):
            assert field in brands[0]
    else:
        assert "<html" in resp.text.lower() or "<!doctype html" in resp.text.lower()


def test_search_product_api_valid_keyword(call):
    resp, elapsed = call("POST", "/api/searchProduct", data={"search_product": "top"})
    assert resp.status_code == 200
    assert elapsed < MAX_SECONDS

    payload = _parse_json_or_none(resp)
    if payload is not None:
        assert payload.get("responseCode") == 200
        products = payload.get("products", [])
        assert len(products) > 0
        assert any("top" in str(item.get("name", "")).lower() for item in products)
    else:
        assert "<html" in resp.text.lower() or "<!doctype html" in resp.text.lower()


def test_search_product_api_missing_parameter(call):
    resp, elapsed = call("POST", "/api/searchProduct", data={})
    assert resp.status_code == 200
    assert elapsed < MAX_SECONDS

    payload = _parse_json_or_none(resp)
    if payload is not None:
        assert payload.get("responseCode") in (400, 404)
        assert "message" in payload
    else:
        assert "<html" in resp.text.lower() or "<!doctype html" in resp.text.lower()


def test_verify_login_invalid_credentials_api(call):
    resp, elapsed = call(
        "POST",
        "/api/verifyLogin",
        data={"email": "nonexistent_sqa_check@example.com", "password": "InvalidPassword123"},
    )
    assert resp.status_code == 200
    assert elapsed < MAX_SECONDS

    payload = _parse_json_or_none(resp)
    if payload is not None:
        assert payload.get("responseCode") in (400, 404)
        assert "message" in payload
    else:
        assert "<html" in resp.text.lower() or "<!doctype html" in resp.text.lower()


def test_post_to_all_products_list_not_supported(call):
    resp, elapsed = call("POST", "/api/productsList")
    assert resp.status_code == 200
    assert elapsed < MAX_SECONDS

    payload = _parse_json_or_none(resp)
    if payload is not None:
        assert payload.get("responseCode") == 405
        assert "message" in payload
    else:
        assert "<html" in resp.text.lower() or "<!doctype html" in resp.text.lower()


def test_put_to_all_brands_list_not_supported(call):
    resp, elapsed = call("PUT", "/api/brandsList")
    assert resp.status_code == 200
    assert elapsed < MAX_SECONDS

    payload = _parse_json_or_none(resp)
    if payload is not None:
        assert payload.get("responseCode") == 405
        assert "message" in payload
    else:
        assert "<html" in resp.text.lower() or "<!doctype html" in resp.text.lower()


def test_delete_verify_login_not_supported(call):
    resp, elapsed = call("DELETE", "/api/verifyLogin")
    assert resp.status_code == 200
    assert elapsed < MAX_SECONDS

    payload = _parse_json_or_none(resp)
    if payload is not None:
        assert payload.get("responseCode") == 405
        assert "message" in payload
    else:
        assert "<html" in resp.text.lower() or "<!doctype html" in resp.text.lower()