"""REST client handling, including TapDynamicsFinanceStream base class."""

from pathlib import Path
from typing import Any, Dict, Optional

import requests
from memoization import cached
from singer_sdk.streams import RESTStream

from tap_dynamics_finance.auth import TapDynamicsFinanceAuthenticator

SCHEMAS_DIR = Path(__file__).parent / Path("./schemas")


class TapDynamicsFinanceStream(RESTStream):
    """TapDynamicsFinance stream class."""

    _page_size = 50
    offset = 0

    @property
    def url_base(self) -> str:
        """Return the API URL root, configurable via tap settings."""
        return f"https://{self.config['subdomain']}.operations.dynamics.com/data"

    records_jsonpath = "$.value[*]"  # Or override `parse_response`.
    next_page_token_jsonpath = "$.next_page"  # Or override `get_next_page_token`.

    @property
    @cached
    def authenticator(self) -> TapDynamicsFinanceAuthenticator:
        """Return a new authenticator object."""
        return TapDynamicsFinanceAuthenticator.create_for_stream(self)

    @property
    def http_headers(self) -> dict:
        """Return the http headers needed."""
        headers = {}
        if "user_agent" in self.config:
            headers["User-Agent"] = self.config.get("user_agent")
        return headers

    def get_next_page_token(
        self, response: requests.Response, previous_token: Optional[Any]
    ) -> Optional[Any]:
        """Return a token for identifying next page or None if no more pages."""

        response = response.json()
        if len(response["value"]) == 0:
            return None

        self.offset = self.offset + self._page_size
        return self.offset

    def get_url_params(
        self, context: Optional[dict], next_page_token: Optional[Any]
    ) -> Dict[str, Any]:
        """Return a dictionary of values to be used in URL parameterization."""
        params: dict = {}
        if next_page_token:
            params["$skip"] = next_page_token

        params["$format"] = "json"
        return params
