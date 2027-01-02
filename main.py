from fastapi import FastAPI
#database
from database.database import engine, Base
#system administration
from app.systemadministration.users.router import router as usersRouter
from app.systemadministration.suppliers.router import router as suppliersRouter
from app.systemadministration.customers.router import router as customersRouter
from app.systemadministration.employees.router import router as EmployeesRouter
from app.systemadministration.auth.router import router as AuthorizationRouter
from app.systemadministration.sessions.router import router as SessionsRouter
from app.systemadministration.system_settings.router import router as SystemSettingsRouter
from app.systemadministration.currencies.router import router as CurrencyRouter
from app.systemadministration.uom.router import router as UomRouter
#inventory
from app.inventory.items.router import router as ItemRouter
from app.inventory.warehouses.router import router as WarehouseRouter
from app.inventory.stock.stock_ledger.router import router as StockLedgerRouter
from app.inventory.stock.stock_balance.router import router as StockBalanceRouter
from app.inventory.stock.stock_entry.router import router as StockEntryRouter
from app.inventory.stock.stock_reconciliation.router import router as StockReconciliationRouter
from app.inventory.stock.stock_reservation.router import router as StockReservationRouter
from app.inventory.tracking_items.router import router as TrackingRouter
from app.inventory.reorder.router import router as ReorderRouter
#purchasing
from app.purchasing.payment_terms.router import router as PaymentTermsRouter
from app.purchasing.material_request.router import router as MaterialRequestRouter
from app.purchasing.quotations.request_for_quotation.router import router as RequestForQuotationRouter
from app.purchasing.quotations.supplier_quotation.router import router as SupplierQuotationRouter
from app.purchasing.purchase_order.router import router as PurchaseOrderRouter
from app.purchasing.purchase_receipt.router import router as PurchaseReceiptRouter
from app.purchasing.purchase_invoice.router import router as PurchaseInvoiceRouter
from app.purchasing.purchase_return.router import router as PurchaseReturnRouter
from app.purchasing.supplier_item.router import router as SupplierItemRouter
#sales
from app.sales.sales_payment_terms.router import router as SalesPaymentTermsRouter
from app.sales.customer_settings.customer_groups.router import router as CustomerGroupRouter
from app.sales.customer_settings.territories.router import router as TerritoryRouter
from app.sales.price_lists.router import router as PriceListRouter
from app.sales.pricing_rules.router import router as PricingRulesRouter
from app.sales.sales_quotation.router import router as SalesQuotationRouter
from app.sales.sales_order.router import router as SalesOrderRouter
from app.sales.delivery_note.router import router as DeliveryNoteRouter
from app.sales.sales_invoices.router import router as SalesInvoiceRouter
from app.sales.returns.sales_return.router import router as SalesReturnRouter
from app.sales.returns.credit_note.router import router as CreditNoteRouter
from app.payment_tracking.router import router as PaymentTrackingRouter
from app.sales.sales_commissions.router import router as SalesCommissionRouter
from app.sales.sales_pricing_history.router import router as SalesPricingHistoryRouter
# accounting
from app.accounting.foundations.company.router import router as CompanyRouter
from app.accounting.foundations.fiscal_year.router import router as FiscalYearRouter
from app.accounting.foundations.accounting_periods.router import router as AccountingPeriodRouter
from app.accounting.foundations.chart_of_accounts.router import router as COARouter
from app.accounting.foundations.company_account_settings.router import router as CompanyAccountSettingRouter

Base.metadata.create_all(bind=engine)
app=FastAPI()

app.include_router(EmployeesRouter)
app.include_router(customersRouter)
app.include_router(suppliersRouter)
app.include_router(usersRouter)
app.include_router(AuthorizationRouter)
app.include_router(SessionsRouter)
app.include_router(SystemSettingsRouter)
app.include_router(CurrencyRouter)
app.include_router(UomRouter)
app.include_router(ItemRouter)
app.include_router(WarehouseRouter)
app.include_router(StockLedgerRouter)
app.include_router(StockBalanceRouter)
app.include_router(StockEntryRouter)
app.include_router(StockReconciliationRouter)
app.include_router(StockReservationRouter)
app.include_router(TrackingRouter)
app.include_router(ReorderRouter)
app.include_router(PaymentTermsRouter)
app.include_router(MaterialRequestRouter)
app.include_router(RequestForQuotationRouter)
app.include_router(SupplierQuotationRouter)
app.include_router(PurchaseOrderRouter)
app.include_router(PurchaseReceiptRouter)
app.include_router(PurchaseInvoiceRouter)
app.include_router(PurchaseReturnRouter)
app.include_router(SupplierItemRouter)
app.include_router(SalesPaymentTermsRouter)
app.include_router(CustomerGroupRouter)
app.include_router(TerritoryRouter)
app.include_router(PriceListRouter)
app.include_router(PricingRulesRouter)
app.include_router(SalesQuotationRouter)
app.include_router(SalesOrderRouter)
app.include_router(DeliveryNoteRouter)
app.include_router(SalesInvoiceRouter)
app.include_router(SalesReturnRouter)
app.include_router(CreditNoteRouter)
app.include_router(PaymentTrackingRouter)
app.include_router(SalesCommissionRouter)
app.include_router(SalesPricingHistoryRouter)
app.include_router(CompanyRouter)
app.include_router(FiscalYearRouter)
app.include_router(AccountingPeriodRouter)
app.include_router(COARouter)
app.include_router(CompanyAccountSettingRouter)