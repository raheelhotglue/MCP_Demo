"""TapDynamicsFinance tap class."""

from typing import List

from singer_sdk import Stream, Tap
from singer_sdk import typing as th  # JSON schema typing helpers

# TODO: Import your custom stream types here:
from tap_dynamics_finance.streams import CustomersStream, ProductsStream

STREAM_TYPES = [
    CustomersStream,
    ProductsStream,
]


class TapTapDynamicsFinance(Tap):
    """TapDynamicsFinance tap class."""

    name = "tap-dynamics-finance"

    config_jsonschema = th.PropertiesList(
        th.Property("client_id", th.StringType, required=True),
        th.Property("client_secret", th.StringType, required=True),
        th.Property("refresh_token", th.StringType, required=True),
        th.Property("redirect_uri", th.StringType),
        th.Property("subdomain", th.StringType),
        th.Property("start_date", th.DateTimeType),
    ).to_dict()

    def discover_streams(self) -> List[Stream]:
        """Return a list of discovered streams."""
        return [stream_class(tap=self) for stream_class in STREAM_TYPES]


if __name__ == "__main__":
    TapTapDynamicsFinance.cli()
