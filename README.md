# tap-dynamics-finance

`tap-dynamics-finance` is a Singer tap for Microsoft Dynamics 365 Finance and Operations.

Built with the Singer SDK for Singer Taps.

## Installation

```bash
pipx install tap-dynamics-finance
```

Or install from source:

```bash
git clone https://github.com/your-repo/tap-dynamics-finance.git
cd tap-dynamics-finance
pip install -e .
```

## Configuration

### Accepted Config Options

A full list of supported settings and capabilities for this
tap is available by running:

```bash
tap-dynamics-finance --about
```

### Configure using environment variables

This Singer tap will automatically import any environment variables within the working directory's
`.env` if the `--config=ENV` is provided, such that config values will be considered if a matching
environment variable is set either in the terminal context or in the `.env` file.

### Source Authentication and Authorization

This tap requires OAuth2 authentication with Microsoft Dynamics 365 Finance and Operations. You'll need:

- `client_id`: Your application client ID
- `client_secret`: Your application client secret  
- `tenant`: Your tenant ID
- `subdomain`: Your Dynamics 365 Finance and Operations subdomain
- `company`: (Optional) The company data area ID to filter data
- `start_date`: (Optional) Start date for incremental replication
- `discover_all_tables`: (Optional) Whether to discover all available tables

## Usage

You can easily run `tap-dynamics-finance` by itself or in a pipeline using any Singer-compatible orchestrator.

### Executing the Tap Directly

```bash
# Check version
tap-dynamics-finance --version

# Get help
tap-dynamics-finance --help

# Discover available streams
tap-dynamics-finance --config CONFIG --discover > ./catalog.json

# Run the tap
tap-dynamics-finance --config CONFIG --catalog ./catalog.json
```

### Using with Singer Targets

This tap can be used with any Singer-compatible target. For example:

```bash
# With target-jsonl
tap-dynamics-finance --config CONFIG --catalog ./catalog.json > data.txt

# With target-postgres
tap-dynamics-finance --config CONFIG --catalog ./catalog.json > data.txt
```

## Developer Resources

### Initialize your Development Environment

```bash
pipx install poetry
poetry install
```

### Create and Run Tests

Create tests within the `tap_dynamics_finance/tests` subfolder and
  then run:

```bash
poetry run pytest
```

You can also test the `tap-dynamics-finance` CLI interface directly using `poetry run`:

```bash
poetry run tap-dynamics-finance --help
```

### SDK Dev Guide

See the [dev guide](https://sdk.meltano.com/en/latest/dev_guide.html) for more instructions on how to use the SDK to 
develop your own taps and targets.

## Available Streams

This tap provides the following streams:

- `customers` - Customer data
- `products` - Product information
- `vendors` - Vendor data
- `accounts` - Chart of accounts
- `departments` - Department information
- `vendor_invoice_headers` - Vendor invoice headers
- `vendor_invoice_lines` - Vendor invoice line items
- `companies` - Company data
- `products_v2` - Enhanced product information
- `chart_of_accounts` - Chart of accounts details
- `eco_res_categories` - Product categories
- `tax_entities` - Tax transaction entities
- `fiscal_periods` - Fiscal calendar period definitions with start and end dates
- `ledger_fiscal_periods` - Ledger fiscal periods with open/closed status per legal entity

When `discover_all_tables` is enabled, the tap will also discover and create streams for all available tables in your Dynamics 365 Finance and Operations instance.
