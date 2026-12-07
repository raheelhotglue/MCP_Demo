"""Stream type classes for tap-dynamics-finance."""

from singer_sdk import typing as th

from tap_dynamics_finance.client import TapDynamicsFinanceStream


class CustomersStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "customers"
    path = "/CustomersV3"
    primary_keys = ["CustomerAccount", "dataAreaId"]
    replication_key = None
    entity_name = "CustomerV3"


class ProductsStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "products"
    path = "/AllProducts"
    primary_keys = ["ProductNumber"]
    replication_key = None
    entity_name = "EveryProduct"


class ProductsV2Stream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "products_v2"
    path = "/ProductsV2"
    primary_keys = ["ProductNumber"]
    replication_key = None
    entity_name = "ProductV2"


class DepartmentStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "departments"
    path = "/Departments"
    primary_keys = ["PartyNumber"]
    replication_key = None
    entity_name = "Department"


class ChartOfAccountsStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "chart_of_accounts"
    path = "/ChartOfAccounts"
    primary_keys = ["ChartOfAccounts"]
    replication_key = None
    entity_name = "ChartOfAccounts"


class VendorsStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "vendors"
    path = "/VendorsV3"
    primary_keys = ["VendorAccountNumber", "dataAreaId"]
    replication_key = None
    entity_name = "VendorV3"


class VendorInvoiceHeadersStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "vendor_invoice_headers"
    path = "/VendorInvoiceHeaders"
    primary_keys = ["HeaderReference", "dataAreaId"]
    replication_key = None
    entity_name = "VendorInvoiceHeader"


class VendorInvoiceLinesStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "vendor_invoice_lines"
    path = "/VendorInvoiceLines"
    primary_keys = ["HeaderReference", "dataAreaId", "InvoiceLineNumber"]
    replication_key = None
    entity_name = "VendorInvoiceLine"


class CompaniesStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "companies"
    path = "/Companies"
    primary_keys = ["DataArea"]
    replication_key = None
    entity_name = "Company"


class FiscalPeriodsStream(TapDynamicsFinanceStream):
    """Fiscal calendar period definitions with start and end dates."""

    name = "fiscal_periods"
    path = "/FiscalPeriods"
    primary_keys = [
        "Calendar",
        "FiscalYear",
        "StartDate",
        "EndDate",
        "PeriodName",
    ]
    replication_key = None
    entity_name = "FiscalPeriod"


class LedgerFiscalPeriodsStream(TapDynamicsFinanceStream):
    """Ledger fiscal periods with open/closed status per legal entity."""

    name = "ledger_fiscal_periods"
    path = "/LedgerFiscalPeriodsV2"
    primary_keys = [
        "LedgerName",
        "Calendar",
        "YearName",
        "PeriodName",
        "LegalEntityId",
    ]
    replication_key = None
    entity_name = "LedgerFiscalPeriodV2"


class CustomerFinancialDetailsStream(TapDynamicsFinanceStream):
    """Per-customer financial summary: amount due, aging buckets, credit limit,
    open order and disputed balances (F&O entity CustAIAgedBalance)."""

    name = "customerFinancialDetails"
    path = "/CustAIAgedBalances"
    primary_keys = ["dataAreaId", "CustAccount", "AgingPeriodDefinition"]
    replication_key = None
    entity_name = "CustAIAgedBalance"


class AccountsStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "accounts"
    path = "/MainAccountBiEntities"
    primary_keys = ["MainAccountId", "LedgerChartOfAccounts"]
    replication_key = "SysModifiedDateTime"
    entity_name = "MainAccountBiEntity"


class EcoResCategoriesStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "eco_res_categories"
    path = "/EcoResCategoryBiEntities"
    primary_keys = ["Name", "CategoryHierarchy"]
    replication_key = "SysModifiedDateTime"
    entity_name = "EcoResCategoryBiEntity"


class TaxTransBiEntitiesStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "tax_entities"
    path = "/TaxTransBiEntities"
    primary_keys = ["SourceKey", "dataAreaId"]
    replication_key = "SysModifiedDateTime"
    entity_name = "TaxTransBiEntity"


class TaxTransBiEntitiesStream(TapDynamicsFinanceStream):
    """Define custom stream."""

    name = "vendor_transactions_entities"
    path = "/PUZVendTransTableEntity"
    primary_keys = ["PUZVendTransRecId", "Voucher", "AccountNum", "dataAreaId"]
    replication_key = "ModifiedDateTimeVendTrans"
    entity_name = "PUZVendTransTableEntity"

