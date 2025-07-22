"""TapDynamicsFinance tap class."""

from typing import List

import backoff
from singer_sdk import Stream, Tap
from singer_sdk import typing as th
import requests
import xmltodict
from singer_sdk.exceptions import RetriableAPIError, FatalAPIError



from tap_dynamics_finance.streams import (
    CustomersStream,
    ProductsStream,
    VendorsStream,
    AccountsStream,
    DepartmentStream,
    VendorInvoiceHeadersStream,
    VendorInvoiceLinesStream,
    CompaniesStream,
    ProductsV2Stream,
    ChartOfAccountsStream,
    EcoResCategoriesStream,
    TaxTransBiEntitiesStream
)


STREAM_TYPES = [
    CustomersStream,
    ProductsStream,
    VendorsStream,
    AccountsStream,
    DepartmentStream,
    VendorInvoiceLinesStream,
    VendorInvoiceHeadersStream,
    CompaniesStream,
    ProductsV2Stream,
    ChartOfAccountsStream,
    EcoResCategoriesStream,
    TaxTransBiEntitiesStream
]


class TapTapDynamicsFinance(Tap):
    """TapDynamicsFinance tap class."""

    name = "tap-dynamics-finance"
    dynamics_metadata = None

    config_jsonschema = th.PropertiesList(
        th.Property("client_id", th.StringType, required=True),
        th.Property("client_secret", th.StringType, required=True),
        th.Property("refresh_token", th.StringType),
        th.Property("redirect_uri", th.StringType),
        th.Property("subdomain", th.StringType),
        th.Property("start_date", th.DateTimeType),
        th.Property("company", th.StringType, required=True),
    ).to_dict()
        

    @backoff.on_exception(
        backoff.expo,
        (RetriableAPIError, requests.exceptions.RequestException),
        max_tries=5,
        factor=2,
    )
    def get_dynamics_metadata(self):
        # avoid requesting dynamics metadata on every stream discovery
        if self.dynamics_metadata:
            return self.dynamics_metadata
        else:
            url = f"https://{self.config['subdomain']}.operations.dynamics.com/data/$metadata"
            metadata = requests.get(url=url)
            if metadata.status_code == 200:
                metadata = xmltodict.parse(metadata.text)
                self.dynamics_metadata = metadata["edmx:Edmx"]["edmx:DataServices"][
                    "Schema"
                ][0]["EntityType"]
                return self.dynamics_metadata
            elif metadata.status_code == 429 or 500 <= metadata.status_code < 600:
                self.logger.info(f"Failed to get dynamics metadata. Response: {metadata.text}, Status Code: {metadata.status_code}. Attempting to retry.")
                raise RetriableAPIError(f"Failed to get dynamics metadata: {metadata.status_code}", metadata)
            else:
                self.logger.info(f"Failed to get dynamics metadata. Response: {metadata.text}, Status Code: {metadata.status_code}.")
                raise FatalAPIError(f"Failed to get dynamics metadata: {metadata.status_code}", metadata)
        
    def discover_streams(self) -> List[Stream]:
        """Return a list of discovered streams."""
        self.get_dynamics_metadata()
        return [stream_class(tap=self) for stream_class in STREAM_TYPES]


if __name__ == "__main__":
    TapTapDynamicsFinance.cli()
