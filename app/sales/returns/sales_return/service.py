from app.sales.returns.sales_return import repository
from app.systemadministration.customers import repository as customerRepository
from app.sales.delivery_note import repository as dnRepository
from app.sales.sales_invoices import repository as siRepository
from app.inventory.warehouses import repository as warehouseRepository
from app.inventory.items import repository as itemRepository
from app.systemadministration.uom import repository as uomRepository
from app.inventory.tracking_items import repository as trackingRepository
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.sales.returns.sales_return.schemas import HeaderCreate, HeaderUpdate
from app.sales.delivery_note.enums import Status as dnStatus
from decimal import Decimal
from app.sales.returns.sales_return.enums import ReturnStatus, ReturnCondition
from app.inventory.tracking_items.enums import BatchStatus
from app.inventory.stock.stock_ledger.schemas import StockLedgerCreate
from app.inventory.stock.stock_ledger import service as slService

def get_sales_returns(db: Session):
    sales_returns = repository.get_sales_returns(db)
    if not sales_returns:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Sales Returns were found")
    return sales_returns

def get_sales_return_by_id(db: Session, return_id: int):
    sales_return = repository.get_sales_return_by_id(db, return_id)
    if sales_return is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Return ID is not found")
    return sales_return

def get_sales_returns_by_delivery_note_id(db: Session, note_id:int):
    sales_returns = repository.get_sales_returns_by_delivery_note_id(db, note_id)
    if not sales_returns:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not linked with a Sales Return")
    return sales_returns

def get_sales_returns_by_sales_invoice_id(db: Session, invoice_id: int):
    sales_returns = repository.get_sales_returns_by_sales_invoice_id(db, invoice_id)
    if not sales_returns:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not linked with a Sales Return")
    return sales_returns

def get_sales_returns_by_warehouse_id(db: Session, warehouse_id: int):
    sales_returns = repository.get_sales_returns_by_warehouse_id(db, warehouse_id)
    if not sales_returns:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not linked with a Sales Return")
    return sales_returns

def get_sales_returns_by_item_id(db: Session, item_id: int):
    sales_returns = repository.get_sales_returns_by_item_id(db, item_id)
    if not sales_returns:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not linked with a Sales Return")
    return sales_returns

def get_sales_returns_by_batch_id(db: Session, batch_id: int):
    sales_returns = repository.get_sales_returns_by_batch_id(db, batch_id)
    if not sales_returns:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not linked with a Sales Return")
    return sales_returns

def create_sales_return(db: Session, new_return: HeaderCreate):
    existing_return = repository.get_sales_return_by_document_number(db, new_return.document_number)
    if existing_return is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Return already exists")

    customer = customerRepository.get_customer_profile_by_id(db, new_return.customer_id)
    if customer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    delivery_note = dnRepository.get_delivery_note_by_id(db, new_return.delivery_note_id)
    if delivery_note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not found")
    if delivery_note.customer_id != new_return.customer_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Customer ID differs from the delivery note customer ID")
    if delivery_note.status not in (dnStatus.COMPLETED.value, dnStatus.TO_BILL.value, dnStatus.PARTIALLY_BILLED.value):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery note must be completed, to bill or partially billed")
    if delivery_note.delivery_date.date() > new_return.return_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return date cannot be before delivered date")
    
    sales_invoice = new_return.sales_invoice_id
    linked_invoice = None
    if sales_invoice is not None:
        linked_invoice = siRepository.get_sales_invoice_by_id(db, sales_invoice)
        if linked_invoice is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not found")
        if linked_invoice.delivery_note_id != new_return.delivery_note_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note ID is not the same as the delivery note submitted in applied Sales Invoice ID")
        if linked_invoice.customer_id != new_return.customer_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Customer ID differs from the Sales Invoice customer ID")
        if linked_invoice.invoice_date.date() > new_return.return_date.date():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return date cannot be before invoiced date")
    else:
        linked_invoice = repository.get_sales_invoice_by_delivery_note_id(db, delivery_note.id)
        if linked_invoice is not None:
            sales_invoice = linked_invoice.id

    warehouse = warehouseRepository.get_warehouse_by_id(db, new_return.warehouse_id)
    if warehouse is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
    if not warehouse.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")

    if not new_return.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Return must have at least one line")

    prepared_lines: list[dict] = []
    for line in new_return.lines:

        if new_return.delivery_note_id is not None and line.delivery_note_line_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note ID cannot be implemented when Delivery Note Line ID is missing")
        if new_return.sales_invoice_id is not None and line.sales_invoice_line_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice ID cannot be implemented when Sales Invoice Line ID is missing")

        dn_line = dnRepository.get_delivery_note_line_by_id(db, line.delivery_note_line_id)
        if dn_line is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note Line ID is not found")
        if dn_line is not None and dn_line.delivery_note_id != new_return.delivery_note_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Header is not linked with the selected Delivery Note ID")
        if new_return.delivery_note_id is None and line.delivery_note_line_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note ID cannot be implemented when Delivery Note ID is missing")
        item_id = dn_line.item_id
        if item_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Item ID is not found")
        if line.item_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is only implemented from Delivery Note Line ID")
        if dn_line.quantity < line.quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than the Delivery Note quantity")
        uom_id = dn_line.uom_id
        if uom_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked UOM ID is not found")
        if line.uom_id is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is only implemented from Delivery Note Line ID")
        conversion_factor = dn_line.conversion_factor
        if conversion_factor is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Conversion Factor is not found")
        if line.conversion_factor is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion factor is only implemented from Delivery Note Line ID")
        if dn_line.batch_id != line.batch_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Batch ID differs from the Delivery Note batch ID")

        sales_invoice_line = line.sales_invoice_line_id
        if sales_invoice_line is not None:
            si_line = siRepository.get_sales_invoice_line_by_id(db, line.sales_invoice_line_id)
            if si_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice Line ID is not found")
            if si_line is not None and si_line.sales_invoice_id != new_return.sales_invoice_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Header is not linked with the selected Sales Invoice ID")
        elif sales_invoice is not None:
            inv_line = repository.get_sales_invoice_line_by_delivery_note_line_id(db, line.delivery_note_line_id)
            if inv_line is not None and inv_line.sales_invoice_id == sales_invoice:
                sales_invoice_line = inv_line.id

        if line.quantity <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity must be positive")

        stock_qty = line.quantity * conversion_factor

        batch = None
        if line.batch_id is not None:
            batch = trackingRepository.get_batch_number_by_id(db, line.batch_id)
            if batch is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not found")

        condition = getattr(line.condition, "value", line.condition)

        prepared_lines.append(
            {
                "delivery_note_line_id": line.delivery_note_line_id,
                "sales_invoice_line_id": sales_invoice_line,
                "item_id": item_id,
                "quantity": line.quantity,
                "uom_id": uom_id,
                "conversion_factor": conversion_factor,
                "stock_quantity": stock_qty,
                "condition": condition,
                "batch_id": line.batch_id,
                "reason": line.reason
            }
        )

    new_data = {
        "document_number": new_return.document_number,
        "customer_id": new_return.customer_id,
        "delivery_note_id": new_return.delivery_note_id,
        "sales_invoice_id": sales_invoice,
        "return_date": new_return.return_date,
        "reason": new_return.reason,
        "warehouse_id": new_return.warehouse_id,
        "status": ReturnStatus.DRAFT.value,
        "remarks": new_return.remarks,
        "created_by": "SYSTEM"
    }
    return repository.create_sales_return(db, new_data, prepared_lines)

def submit_sales_return(db: Session, return_id: int):
    sales_return = repository.get_sales_return_by_id(db, return_id)
    if sales_return is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Return ID is not found")

    if sales_return.status != ReturnStatus.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Return is already submitted")

    if sales_return.status == ReturnStatus.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Cannot submit a cancelled sales return")

    for line in sales_return.lines:
        if line.batch_id is not None:
            batch = trackingRepository.get_batch_number_by_id(db, line.batch_id)
            if batch is not None:
                batch.status = BatchStatus.ACTIVE.value

        stock_qty = Decimal(str(line.quantity or 0))
        if stock_qty > Decimal("0"):
            ledger_entry = StockLedgerCreate(
                item_id=line.item_id,
                batch_id=line.batch_id,
                serial_id=None,
                warehouse_id=sales_return.warehouse_id,
                quantity_delta=int(stock_qty),
                incoming_rate=0.0,
                outgoing_rate=0.0,
                voucher_type = "Sales Return",
                voucher_id = str(sales_return.id),
                voucher_line_id = str(line.id) 
            )
            slService.create_stock_ledger_entry(db, ledger_entry)

    sales_return.status = ReturnStatus.SUBMITTED.value

    db.commit()
    db.refresh(sales_return)
    return sales_return

def cancel_sales_return(db: Session, return_id: int):
    sales_return = repository.get_sales_return_by_id(db, return_id)
    if sales_return is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Return ID is not found")

    if sales_return.status == ReturnStatus.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Return ID is already cancelled")

    if not sales_return.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Return must have at least one line")

    for line in sales_return.lines:
        stock_qty = Decimal(str(line.stock_quantity))
        if stock_qty > Decimal("0"):
            reversal_entry = StockLedgerCreate(
                item_id = line.item_id,
                batch_id = line.batch_id,
                serial_id = None,
                warehouse = sales_return.warehouse_id,
                quantity_delta=-int(stock_qty),
                incoming_rate = 0.0,
                outgoing_rate = 0.0,
            )
            slService.create_stock_ledger_entry(db, reversal_entry)

    db.commit()
    db.refresh(sales_return)
    return sales_return

def update_sales_return(db: Session, return_id: int, update_return: HeaderUpdate):
    sales_return = repository.get_sales_return_by_id(db, return_id)
    if sales_return is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Return ID is not found")

    if sales_return.status != ReturnStatus.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft Sales Return can be edited")

    update_data = update_return.model_dump(exclude_unset=True)
    has_lines = update_data.pop("lines", None)

    for key, value in update_data.items():
        setattr(sales_return, key, value)

    if sales_return.customer_id is not None:
        customer = customerRepository.get_customer_profile_by_id(db, sales_return.customer_id)
        if customer is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    if sales_return.delivery_note_id is not None:
        delivery_note = dnRepository.get_delivery_note_by_id(db, sales_return.delivery_note_id)
        if delivery_note is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not found")
        if delivery_note.customer_id != sales_return.customer_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Customer ID differs from the Delivery Note customer ID")
        if delivery_note.status not in (dnStatus.COMPLETED, dnStatus.TO_BILL.value, dnStatus.PARTIALLY_BILLED.value):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note must be completed, to bill or partially billed")
        if delivery_note.delivery_date.date() > sales_return.return_date.date():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return date cannot be before delivered date")

    sales_invoice = sales_return.sales_invoice_id
    linked_invoice = None
    if sales_invoice is not None:
        linked_invoice = siRepository.get_sales_invoice_by_id(db, sales_invoice)
        if linked_invoice is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice ID is not found")
        if linked_invoice.delivery_note_id != linked_invoice.delivery_note_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note ID differs from the Sales Invoice delivery note")
        if linked_invoice.customer_id != linked_invoice.customer_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Customer ID differs from the Sales Return ID")
        if linked_invoice.invoice_date.date() > sales_return.return_date.date():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return Date cannot be before invoiced date")
    else:
        linked_invoice = repository.get_sales_invoice_by_delivery_note_id(db, delivery_note.id)
        if linked_invoice is not None:
            sales_invoice = linked_invoice.id
    
    if sales_return.warehouse_id is not None:
        warehouse = warehouseRepository.get_warehouse_by_id(db, sales_return.warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
        if not warehouse.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")

    prepared_lines: list[dict] | None = None
    if has_lines is not None:
        if not has_lines or not update_return.lines:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Return must have at least one line")

        prepared_lines = []

        for line in update_return.lines:

            if sales_return.delivery_note_id is not None and line.delivery_note_line_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note cannot be implemented when Delivery Note Line ID is missing")
            if sales_return.sales_invoice_id is not None and line.sales_invoice_line_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Invoice cannot be implemented when Sales Invoice Line ID is missing")

            if line.delivery_note_line_id is not None:
                dn_line = dnRepository.get_delivery_note_line_by_id(db, line.delivery_note_line_id)
                if dn_line is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note Line ID is not found")
                if dn_line is not None and dn_line.delivery_note_id != sales_return.delivery_note_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Header is not linked with the selected Delivery Note ID")
                if sales_return.delivery_note_id is None and line.delivery_note_line_id is not None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note ID cannot be implemented when Delivery Note ID is missing")
                item_id = dn_line.item_id
                if item_id is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Item ID is not found")
                if line.item_id is not None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is only implemented from Delivery Note Line ID")
                if dn_line.quantity < line.quantity:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than the Delivery Note quantity")
                uom_id = dn_line.uom_id
                if uom_id is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked UOM ID is not found")
                if line.uom_id is not None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is only implemented from Delivery Note Line ID")
                conversion_factor = dn_line.conversion_factor
                if conversion_factor is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Linked Conversion Factor is not found")
                if line.conversion_factor is not None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion factor is only implemented from Delivery Note Line ID")
                if dn_line.batch_id != line.batch_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Batch ID differs from the Delivery Note batch ID")

            sales_invoice_line = line.sales_invoice_line_id
            if sales_invoice_line is not None:
                si_line = siRepository.get_sales_invoice_line_by_id(db, line.sales_invoice_line_id)
                if si_line is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Invoice Line ID is not found")
                if si_line is not None and si_line.sales_invoice_id != sales_return.sales_invoice_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Header is not linked with the selected Sales Invoice ID")
            elif sales_invoice is not None:
                inv_line = repository.get_sales_invoice_line_by_delivery_note_line_id(db, line.delivery_note_line_id)
                if inv_line is not None and inv_line.sales_invoice_id == sales_invoice:
                    sales_invoice_line = inv_line.id

            if line.quantity is not None:
                if line.quantity <= Decimal("0"):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity must be positive")

            stock_qty = line.quantity * conversion_factor

            batch = None
            if line.batch_id is not None:
                batch = trackingRepository.get_batch_number_by_id(db, line.batch_id)
                if batch is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not found")

            condition = getattr(line.condition, "value", line.condition)

            prepared_lines.append(
                {
                    "delivery_note_line_id": line.delivery_note_line_id,
                    "sales_invoice_line_id": sales_invoice_line,
                    "item_id": item_id,
                    "quantity": line.quantity,
                    "uom_id": uom_id,
                    "conversion_factor": conversion_factor,
                    "stock_quantity": stock_qty,
                    "condition": condition,
                    "batch_id": line.batch_id,
                    "reason": line.reason
                }
            )

    update_data["sales_invoice_id"] = sales_invoice
    return repository.update_sales_return(db, sales_return, prepared_lines)