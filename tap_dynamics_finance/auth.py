"""TapDynamicsFinance Authentication."""


from singer import utils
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
            return {
                "client_id": self.config["client_id"],
                "client_secret": self.config["client_secret"],
                "grant_type": "client_credentials",
                "resource": f"https://{self.config['subdomain']}.operations.dynamics.com",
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
