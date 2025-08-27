"""TapDynamicsFinance tap class."""

from typing import List

import backoff
from singer_sdk import Tap
from singer_sdk import typing as th
import requests
import xmltodict
from singer_sdk.exceptions import RetriableAPIError, FatalAPIError
from tap_dynamics_finance.client import TapDynamicsFinanceStream
from tap_dynamics_finance.utils import to_snake_case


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
    available_tables = set()

    config_jsonschema = th.PropertiesList(
        th.Property("client_id", th.StringType, required=True),
        th.Property("client_secret", th.StringType, required=True),
        th.Property("refresh_token", th.StringType),
        th.Property("redirect_uri", th.StringType),
        th.Property("subdomain", th.StringType),
        th.Property("start_date", th.DateTimeType),
        th.Property("company", th.StringType),
        th.Property("tenant", th.StringType),
        th.Property("discover_all_tables", th.BooleanType, default=False)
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
            url = f"https://{self.config['subdomain']}.operations.dynamics.com" if self.config.get("subdomain") else self.config.get("base_url")
            if not url:
                raise Exception(f"Either subdomain or base_url need to be provided")
            
            url = f"{url}/data/$metadata"
            metadata = requests.get(url=url)
            if metadata.status_code == 200:
                metadata = xmltodict.parse(metadata.text)
                self.dynamics_metadata = metadata["edmx:Edmx"]["edmx:DataServices"][
                    "Schema"
                ][0]["EntityType"]

                # add data to available tables
                self.available_tables = {d["@Name"] for d in self.dynamics_metadata}

                return self.dynamics_metadata
            elif metadata.status_code == 429 or 500 <= metadata.status_code < 600:
                self.logger.info(f"Failed to get dynamics metadata. Response: {metadata.text}, Status Code: {metadata.status_code}. Attempting to retry.")
                raise RetriableAPIError(f"Failed to get dynamics metadata: {metadata.status_code}", metadata)
            else:
                self.logger.info(f"Failed to get dynamics metadata. Response: {metadata.text}, Status Code: {metadata.status_code}.")
                raise FatalAPIError(f"Failed to get dynamics metadata: {metadata.status_code}", metadata)
        
    def discover_streams(self):
        """Return a list of discovered streams."""
        self.get_dynamics_metadata()

        fixed_stream_tables = set()
        for stream_class in STREAM_TYPES:
            if stream_class.entity_name not in self.available_tables:
                self.logger.info(f"{stream_class.name} is not available, skipping")
                continue
            try:
                fixed_stream_tables.add(stream_class.entity_name)
                yield stream_class(tap=self)
            except Exception as e:
                self.logger.info(f"Not able to add {stream_class.name}, error: {e}")
        
        if not self.config.get("discover_all_tables"):
            return
        
        for table in self.dynamics_metadata:
            table_name = table["@Name"]
            # if one of the fixed streams ins using the table_name ignore
            if table_name in fixed_stream_tables:
                continue
            
            # make table name snake case and use as stream name
            stream_name = to_snake_case(table_name)
            
            # get primary keys
            table_pks = table.get("Key", {}).get("PropertyRef", [])
            table_pks = table_pks if isinstance(table_pks, list) else [table_pks]
            primary_keys = [key["@Name"] for key in table_pks]

            # get replication key (the metadata doesn't show which field should be rep key, most streams use SysModifiedDateTime. using that if available)
            replication_key = None
            fields = table["Property"]
            fields = fields if isinstance(fields, list) else [fields]
            if "SysModifiedDateTime" in [field["@Name"] for field in fields]:
                replication_key = "SysModifiedDateTime"
            
            # create stream
            yield type(
                stream_name,
                (TapDynamicsFinanceStream,),
                {
                    "name": stream_name,
                    "entity_name": table_name,
                    "primary_keys": primary_keys,
                    "replication_key": replication_key
                },
            )(tap=self)

if __name__ == "__main__":
    TapTapDynamicsFinance.cli()
