"""Check that the configured TCN Page token can publish; output no secrets."""

from refresh_tcn_page_token import get_valid_page_token


if __name__ == "__main__":
    get_valid_page_token()
    print("TCN_TOKEN_PREFLIGHT_OK")
