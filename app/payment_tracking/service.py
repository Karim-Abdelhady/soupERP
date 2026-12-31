from fastapi import HTTPException, status
from app.payment_tracking import repository
from app.systemadministration.customers import repository as customerRepository
from app.systemadministration.suppliers import repository as supplierRepository
from app.systemadministration.currencies import repository as currencyRepository
from app.sales.sales_invoices import repository as siRepository
from app.purchasing.purchase_invoice import repository as piRepository
from app.payment_tracking.enums import InvoiceType, PaymentType, PartyType, Status
from sqlalchemy.orm import Session
from decimal import Decimal
from app.payment_tracking.schemas import EntryCreate, EntryUpdate, AllocationCreate, AllocationUpdate
from app.sales.sales_invoices.enums import Status as siStatus
from app.purchasing.purchase_invoice.enums import Status as piStatus

def get_payment_entries(db: Session):
    entries = repository.get_payment_entries(db)
    if not entries:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Payment Entries were found")
    return entries

def get_payment_entry_by_id(db: Session, entry_id: int):
    entry = repository.get_payment_entry_by_id(db, entry_id)
    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Entry ID is not found")
    return entry

def get_payment_entries_by_customer_id(db: Session, customer_id: int):
    entries = repository.get_payment_entries_by_customer_id(db, customer_id)
    if not entries:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not linked with a Payment Entry")
    return entries

def get_payment_entries_by_supplier_id(db: Session, supplier_id: int):
    entries = repository.get_payment_entries_by_supplier_id(db, supplier_id)
    if not entries:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier ID is not linked with a Payment Entry")
    return entries

def get_payment_allocations(db: Session):
    allocations = repository.get_payment_allocations(db)
    if not allocations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "no Payment Allocations were found")
    return allocations

def get_payment_allocation_by_id(db: Session, allocation_id: int):
    allocation = repository.get_payment_allocation_by_id(db, allocation_id)
    if allocation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Allocation ID is not found")
    return allocation

def get_payment_entry_allocations(db: Session, entry_id: int):
    allocations = repository.get_payment_entry_allocations(db, entry_id)
    if not allocations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Entry ID is not linked with a Payment Allocation")
    return allocations

def get_payment_allocations_by_sales_invoice_id(db: Session, invoice_id: int):
    allocations = repository.get_payment_allocations_by_sales_invoice_id(db, invoice_id)
    if not allocations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not linked with a Payment Allocation")
    return allocations

def get_payment_allocations_by_purchase_invoice_id(db: Session, invoice_id: int):
    allocations = repository.get_payment_allocations_by_purchase_invoice_id(db, invoice_id)
    if not allocations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not linked with a Payment Allocation")
    return allocations

def get_sales_payment_allocations(db: Session):
    allocations = repository.get_sales_payment_allocations(db)
    if not allocations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Sales Invoices linked with Payment Allocation")
    return allocations

def get_purchase_payment_allocations(db: Session):
    allocations = repository.get_purchase_payment_allocations(db)
    if not allocations:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Purchase Invoices linked with Payment Allocation")
    return allocations

def create_payment_entry(db: Session, new_entry: EntryCreate):
    existing_payment_entry = repository.get_payment_entry_by_payment_number(db, new_entry.payment_number)
    if existing_payment_entry is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Payment Entry already exists")

    party_type = getattr(new_entry.party_type, "value", new_entry.party_type)
    payment_type = getattr(new_entry.payment_type, "value", new_entry.payment_type)
    if party_type == PartyType.CUSTOMER.value:
        if new_entry.supplier_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Change the party type to supplier")
        else:
            customer = customerRepository.get_customer_profile_by_id(db, new_entry.customer_id)
            if customer is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found") 
        payment_type = PaymentType.RECEIVE.value
    elif party_type == PartyType.SUPPLIER.value:
        if new_entry.customer_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Change the party type to customer")
        else:
            supplier = supplierRepository.get_supplier_by_supplier_id(db, new_entry.supplier_id)
            if supplier is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier ID is not found")
        payment_type = PaymentType.PAY.value
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Please choose a party type")

    currency = currencyRepository.get_currency_by_id(db, new_entry.currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    if new_entry.amount <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Amount must be positive")

    unallocated_amount = new_entry.amount

    new_data = {
        "payment_number": new_entry.payment_number,
        "party_type": party_type,
        "customer_id": new_entry.customer_id,
        "supplier_id": new_entry.supplier_id,
        "payment_type": payment_type,
        "currency_id": new_entry.currency_id,
        "amount": new_entry.amount,
        "unallocated_amount": unallocated_amount,
        "payment_method": new_entry.payment_method,
        "reference_number": new_entry.reference_number,
        "status": Status.DRAFT.value
    }
    return repository.create_payment_entry(db, new_data)

def submit_payment_entry(db: Session, entry_id: int):
    entry = repository.get_payment_entry_by_id(db, entry_id)
    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Entry ID is not found")

    if entry.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft Payment Entry can be submitted")

    entry.status = Status.SUBMITTED.value

    db.commit()
    db.refresh(entry)
    return entry

def cancel_payment_entry(db: Session, entry_id: int):
    entry = repository.get_payment_entry_by_id(db, entry_id)
    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Entry ID is not found")

    if entry.status == Status.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Payment Entry ID is already cancelled")

    entry.status = Status.CANCELLED.value

    db.commit()
    db.refresh(entry)
    return entry

def update_payment_entry(db: Session, entry_id: int, update_entry: EntryUpdate):
    entry = repository.get_payment_entry_by_id(db, entry_id)
    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Entry ID is not found")

    if entry.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft payment entries can be edited")

    party_type = getattr(entry.party_type, "value", entry.party_type)
    payment_type = getattr(entry.payment_type, "value", entry.payment_type)
    if party_type == PartyType.CUSTOMER.value:
        if entry.supplier_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Change the party type to supplier")
        else:
            customer = customerRepository.get_customer_profile_by_id(db, entry.customer_id)
            if customer is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")
        payment_type = PaymentType.RECEIVE.value
    elif party_type == PartyType.SUPPLIER.value:
        if entry.customer_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Change the party type to customer")
        else:
            supplier = supplierRepository.get_supplier_by_supplier_id(db, entry.supplier_id)
            if supplier is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier ID is not found")
        payment_type = PaymentType.PAY.value
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Please choose a party type")

    if entry.currency_id is not None:
        currency = currencyRepository.get_currency_by_id(db, entry.currency_id)
        if currency is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
        if not currency.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    if entry.amount <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Amount must be positive")

    update_data = update_entry.model_dump(exclude_unset=True)
    update_data["party_type"] = party_type
    update_data["payment_type"] = payment_type
    update_data["status"] = Status.DRAFT.value
    for key, value in update_data.items():
        setattr(entry, key, value)

    return repository.update_payment_entry(db, entry)

def create_payment_allocation(db: Session, new_allocation: AllocationCreate):

    payment_entry = repository.get_payment_entry_by_id(db, new_allocation.payment_entry_id)
    if payment_entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Entry ID is not found")

    invoice_type = getattr(new_allocation.invoice_type, "value", new_allocation.invoice_type)
    if invoice_type == InvoiceType.SALES_INVOICE.value:
        if new_allocation.purchase_invoice_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Change the invoice type to purchase invoice")
        else:
            sales_invoice = siRepository.get_sales_invoice_by_id(db, new_allocation.sales_invoice_id)
            if sales_invoice is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not found")
            if sales_invoice.status not in (siStatus.UNPAID.value, siStatus.PARTIALLY_PAID.value, siStatus.OVERDUE.value):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice must be unpaid, partially paid, or overdue to allocate payment")
            if sales_invoice.grand_total < new_allocation.allocated_amount:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount is more than the Sales Invoice's grand total")
            if sales_invoice.outstanding_amount < new_allocation.allocated_amount:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount is more than the Sales Invoice's outstanding amount")
            paid_amount = sales_invoice.paid_amount
            sales_invoice.paid_amount = paid_amount + new_allocation.allocated_amount
            sales_invoice.outstanding_amount = sales_invoice.grand_total - sales_invoice.paid_amount
    elif invoice_type == InvoiceType.PURCHASE_INVOICE.value:
        if new_allocation.sales_invoice_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Change thet invoice type to sales invoice")
        else:
            purchase_invoice = piRepository.get_purchase_invoice_by_id(db, new_allocation.purchase_invoice_id)
            if purchase_invoice is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not found")
            if purchase_invoice.status not in (piStatus.SUBMITTED.value, piStatus.PARTIALLY_PAID.value, piStatus.OVERDUE.value):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice must be submitted, partially paid, or overdue to allocate payment")
            if purchase_invoice.grand_total < new_allocation.allocated_amount:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount is more than the Purchase Invoice's grand total")
            if purchase_invoice.outstanding_amount < new_allocation.allocated_amount:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount is more than the Purchase Invoice's outstanding amount")
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Please choose a invoice type")

    unallocated_amount = payment_entry.unallocated_amount
    allocated_amount = new_allocation.allocated_amount

    if allocated_amount <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount must be positive")

    if allocated_amount > unallocated_amount:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount is more than the Payment Entry's unallocated amount")

    payment_entry.unallocated_amount = unallocated_amount - allocated_amount

    new_data = {
        "payment_entry_id": new_allocation.payment_entry_id,
        "invoice_type": invoice_type,
        "sales_invoice_id": new_allocation.sales_invoice_id,
        "purchase_invoice_id": new_allocation.purchase_invoice_id,
        "allocated_amount": allocated_amount
    }
    return repository.create_payment_allocation(db, new_data)

def update_payment_allocation(db: Session, allocation_id: int, update_allocation: AllocationUpdate):
    allocation = repository.get_payment_allocation_by_id(db, allocation_id)
    if allocation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Allocation ID is not found")

    if allocation.payment_entry_id is not None:
        payment_entry = repository.get_payment_entry_by_id(db, allocation.payment_entry_id)
        if payment_entry is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Entry ID is not found")

    if allocation.allocated_amount <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount must be positive")

    invoice_type = getattr(allocation.invoice_type, "value", allocation.invoice_type)
    if invoice_type == InvoiceType.SALES_INVOICE.value:
        if allocation.purchase_invoice_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Change the invoice type to purchase invoice")
        else:
            sales_invoice = siRepository.get_sales_invoice_by_id(db, allocation.sales_invoice_id)
            if sales_invoice is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not found")
            if sales_invoice.status not in (siStatus.UNPAID.value, siStatus.PARTIALLY_PAID.value, siStatus.OVERDUE.value):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice must be unpaid, partially paid, or overdue to allocate payment")
            if sales_invoice.grand_total < allocation.allocated_amount:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount is more than the Sales Invoice's grand total")
            if sales_invoice.outstanding_amount < allocation.allocated_amount:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount is more than the Sales Invoice's outstanding amount")
            sales_invoice.paid_amount = allocation.allocated_amount
    elif invoice_type == InvoiceType.PURCHASE_INVOICE.value:
        if allocation.sales_invoice_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Change thet invoice type to sales invoice")
        else:
            purchase_invoice = piRepository.get_purchase_invoice_by_id(db, allocation.purchase_invoice_id)
            if purchase_invoice is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not found")
            if purchase_invoice.status not in (piStatus.SUBMITTED.value, piStatus.PARTIALLY_PAID.value, piStatus.OVERDUE.value):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice must be submitted, partially paid, or overdue to allocate payment")
            if purchase_invoice.grand_total < allocation.allocated_amount:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount is more than the Purchase Invoice's grand total")
            if purchase_invoice.outstanding_amount < allocation.allocated_amount:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Allocated amount is more than the Purchase Invoice's outstanding amount")
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Please choose a invoice type")

    update_data = update_allocation.model_dump(exclude_unset=True)
    update_data["invoice_type"] = invoice_type
    for key, value in update_data.items():
        setattr(allocation, key, value)

    return repository.update_payment_allocation(db, allocation)