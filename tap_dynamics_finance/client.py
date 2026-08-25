"""REST client handling, including TapDynamicsFinanceStream base class."""

from pathlib import Path
from typing import Any, Dict, Optional

import requests
from memoization import cached
from singer_sdk.streams import RESTStream

from tap_dynamics_finance.auth import TapDynamicsFinanceAuthenticator
import xmltodict
from singer_sdk import typing as th
from backports.cached_property import cached_property
from pendulum import parse


SCHEMAS_DIR = Path(__file__).parent / Path("./schemas")


class TapDynamicsFinanceStream(RESTStream):
    """TapDynamicsFinance stream class."""

    _page_size = 50
    offset = 0
    dynamics_metadata = None
    entity_name = None

    @property
    def url_base(self) -> str:
        """Return the API URL root, configurable via tap settings."""
        if self.config.get("base_url"):
            return f"{self.config['base_url']}/data"
        elif self.config.get("subdomain"):
            return f"https://{self.config['subdomain']}.operations.dynamics.com/data"
        else:
            raise Exception(f"Either 'base_url' or 'subdomain' should be passed in the config.")

    records_jsonpath = "$.value[*]"  # Or override `parse_response`.
    next_page_token_jsonpath = "$.next_page"  # Or override `get_next_page_token`.

    @property
    @cached
    def authenticator(self) -> TapDynamicsFinanceAuthenticator:
        """Return a new authenticator object."""
        tenant = self.config.get("tenant")
        return TapDynamicsFinanceAuthenticator.create_for_stream(self, tenant)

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

        self.offset = self.offset + len(response["value"])
        return self.offset
    
    def get_starting_time(self, context):
        start_date = self.config.get("start_date")
        if start_date:
            start_date = parse(self.config.get("start_date"))
        rep_key = self.get_starting_timestamp(context)
        return rep_key or start_date

    def get_url_params(
        self, context: Optional[dict], next_page_token: Optional[Any]
    ) -> Dict[str, Any]:
        """Return a dictionary of values to be used in URL parameterization."""
        params: dict = {}
        params["cross-company"] = True
        company = self.config.get("company")
        if hasattr(self, "params"):
            params.update(self.params)
        if next_page_token:
            params["$skip"] = next_page_token
        if company:
            for company_field in ("dataAreaId", "LegalEntityId"):
                if company_field in self.primary_keys:
                    params["$filter"] = f"{company_field} eq '{company}'"
                    break
        start_date = self.get_starting_time(context)
        if self.replication_key and start_date:
            start_date = start_date.strftime('%Y-%m-%dT%H:%M:%SZ')
            date_filter = f"{self.replication_key} gt {start_date}"
            if params.get("$filter"):
                params["$filter"] = f"{params.get('$filter')} and {date_filter}"
            else:
                params["$filter"] = date_filter
        params["$format"] = "json"
        return params
    
    @cached_property
    def all_schemas(self):
        # Use tap-level caching if available
        if hasattr(self._tap, '_cached_schemas'):
            return self._tap._cached_schemas
        
        all_schemas = {}
        try:
            for entity in self._tap.dynamics_metadata:
                all_schemas[entity["@Name"]] = self.generate_schema(
                    entity["Property"]
                )
            # Cache at tap level for reuse across streams
            self._tap._cached_schemas = all_schemas
        except Exception as e:
            raise Exception(e)
        return all_schemas

    def get_dynamics_metadata(self):
        # avoid requesting dynamics metadata on every stream discovery
        if self.dynamics_metadata:
            return self.dynamics_metadata
        else:
            url = f"{self.url_base}/$metadata"
            metadata = requests.get(url=url)
            if metadata.status_code == 200:
                metadata = xmltodict.parse(metadata.text)
                self.dynamics_metadata = metadata["edmx:Edmx"]["edmx:DataServices"][
                    "Schema"
                ][0]["EntityType"]
            return self.dynamics_metadata

    def generate_schema(self, metadata):
        properties = []

        if isinstance(metadata, dict):
            metadata = [metadata]
        for field in metadata:
            field_name = field["@Name"]
            field_type = None

            if "@Type" in field:
                field_type = field["@Type"].split(".")[
                    -1
                ]  # Extracting the type without "Edm."

            # Handling different data types
            if field_type == "Guid":
                data_type = th.StringType
            elif field_type == "String":
                data_type = th.StringType
            elif field_type == "Stream":
                data_type = (
                    th.StringType
                )  # Assuming Stream is mapped to string for simplicity
            elif field_type in ["Int32", "Decimal", "Int64"]:
                data_type = th.NumberType
            elif field_type == "DateTimeOffset":
                data_type = th.DateTimeType
            elif field_type == "Boolean":
                data_type = th.BooleanType
            else:
                data_type = (
                    th.StringType
                )  # Default to string if type is unknown or not handled

            # Creating property in the Singer schema for the field
            _property = th.Property(field_name, data_type)
            properties.append(_property)

        if len(properties) > 0:
            return th.PropertiesList(*properties).to_dict()
        else:
            raise Exception(f"Unable to prepare schema for stream {self.name}")

    @cached_property
    def schema(self) -> dict:
        all_schema = self.all_schemas
        if self.entity_name in all_schema:
            return all_schema[self.entity_name]
