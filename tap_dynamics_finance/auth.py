"""TapDynamicsFinance Authentication."""


import backoff
import requests

from singer import utils
from singer_sdk.helpers._util import utc_now
from singer_sdk.exceptions import RetriableAPIError
from singer_sdk.authenticators import OAuthAuthenticator, SingletonMeta


# The SingletonMeta metaclass makes your streams reuse the same authenticator instance.
# If this behaviour interferes with your use-case, you can remove the metaclass.
class TapDynamicsFinanceAuthenticator(OAuthAuthenticator, metaclass=SingletonMeta):
    """Authenticator class for TapDynamicsFinance."""

    @property
    def oauth_request_body(self) -> dict:
        """Define the OAuth request body for the TapDynamicsFinance API."""
        if self.config.get("refresh_token"):
            return {
                # 'resource': 'https://login.microsoftonline.com/common/oauth2/token',
                "client_id": self.config["client_id"],
                "client_secret": self.config["client_secret"],
                "redirect_uri": self.config["redirect_uri"],
                "refresh_token": self.config["refresh_token"],
                "grant_type": "refresh_token",
            }
        else:
            # get subdomain
            if self._config.get("subdomain"):
                subdomain = self._config["subdomain"]
            else:
                subdomain = self._config.get("base_url").replace("https://", "").replace(".operations.dynamics.com", "")
            
            # return payload 
            return {
                "client_id": self.config["client_id"],
                "client_secret": self.config["client_secret"],
                "grant_type": "client_credentials",
                "resource": f"https://{subdomain}.operations.dynamics.com",
            }

    def is_token_valid(self) -> bool:
        """Check if token is valid.

        Returns:
            True if the token is valid (fresh).
        """
        if self.expires_in is not None:
            self.expires_in = int(self.expires_in)
        if self.last_refreshed is None:
            return False
        if not self.expires_in:
            return True
        if self.expires_in > (utils.now() - self.last_refreshed).total_seconds():
            return True
        return False

    @classmethod
    def create_for_stream(
        cls, stream, tenant=None
    ) -> "TapDynamicsFinanceAuthenticator":
        if tenant:
            auth_endpoint = f"https://login.microsoftonline.com/{tenant}/oauth2/token"
        else:
            auth_endpoint = "https://login.microsoftonline.com/common/oauth2/token"
        return cls(
            stream=stream,
            auth_endpoint=auth_endpoint,
        )

    @backoff.on_exception(
        backoff.expo,
        (RetriableAPIError, requests.exceptions.RequestException),
        max_tries=3,
        factor=2,
    )
    def update_access_token(self) -> None:
        """Update `access_token` along with: `last_refreshed` and `expires_in`.

        Raises:
            RuntimeError: When OAuth login fails.
        """
        request_time = utc_now()
        auth_request_payload = self.oauth_request_payload
        token_response = requests.post(self.auth_endpoint, data=auth_request_payload)
        try:
            token_response.raise_for_status()
            self.logger.info("OAuth authorization attempt was successful.")
        except Exception as ex:
            raise RetriableAPIError(
                f"Failed OAuth login, response was '{token_response.json()}'. {ex}"
            )
        token_json = token_response.json()
        self.access_token = token_json["access_token"]
        self.expires_in = token_json.get("expires_in", self._default_expiration)
        if self.expires_in is None:
            self.logger.debug(
                "No expires_in received in OAuth response and no "
                "default_expiration set. Token will be treated as if it never "
                "expires."
            )
        self.last_refreshed = request_time