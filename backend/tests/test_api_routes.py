from portfolio_api.main import app


def test_api_routes_are_mounted_under_api_prefix() -> None:
    paths = {route.path for route in app.routes}

    assert {
        "/api/signup",
        "/api/login",
        "/api/generate-portfolio",
        "/api/portfolios/{profile_id}",
    } <= paths
    assert "/login" not in paths
