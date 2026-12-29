from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.sales.delivery_note import repository
from app.sales.delivery_note.enums import Status, DeliveryStatus
from app.systemadministration.customers import repository as customerRepository
from app.sales.sales_order import repository as soRepository
from app.inventory.items import repository as itemRepository
from app.inventory.warehouses import repository as warehouseRepository
from app.systemadministration.uom import repository as uomRepository
from app.inventory.tracking_items import repository as trackingRepository
from app.sales.delivery_note.schemas import HeaderCreate, HeaderUpdate, RejectQuantity
from app.sales.sales_order.enums import Status as soStatus
from datetime import datetime, timezone
from decimal import Decimal
from app.inventory.tracking_items.enums import BatchStatus, SerialStatus
from app.inventory.stock.stock_ledger import service as slService
from app.inventory.stock.stock_ledger.schemas import StockLedgerCreate
from app.sales.sales_invoices.schemas import LineCreate as siLineCreate
from app.sales.sales_invoices.schemas import HeaderCreate as siHeaderCreate
from app.sales.sales_invoices.enums import Status as siStatus
from app.sales.sales_invoices import service as siService

def get_delivery_notes(db: Session):
    notes = repository.get_delivery_notes(db)
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Delivery Notes were found")
    return notes

def get_delivery_note_by_id(db: Session, note_id: int):
    note = repository.get_delivery_note_by_id(db, note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not found")
    return note

def get_delivery_notes_by_customer_id(db: Session, customer_id: int):
    notes = repository.get_delivery_notes_by_customer_id(db, customer_id)
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID does not have a Delivery Note")
    return notes

def get_delivery_notes_by_sales_order_id(db: Session, order_id: int):
    notes = repository.get_delivery_notes_by_sales_order_id(db, order_id)
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not linked with a Delivery Note")
    return notes

def get_delivery_notes_by_item_id(db: Session, item_id: int):
    notes = repository.get_delivery_notes_by_item_id(db, item_id)
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID does not have a Delivery Note")
    return notes

def get_delivery_notes_by_warehouse_id(db: Session, warehouse_id: int):
    notes = repository.get_delivery_notes_by_warehouse_id(db, warehouse_id)
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID does not have a Delivery Note")
    return notes

def get_delivery_notes_by_batch_id(db: Session, batch_id: int):
    notes = repository.get_delivery_notes_by_batch_id(db, batch_id)
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not linked with a Delivery Note")
    return notes

def get_delivery_notes_by_serial_id(db: Session, serial_id: int):
    notes = repository.get_delivery_notes_by_serial_id(db, serial_id)
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Serial ID is not linked with a Delivery Note")
    return notes

def create_delivery_note(db: Session, new_note: HeaderCreate):
    existing_delivery_note = repository.get_delivery_note_by_document_number(db, new_note.document_number)
    if existing_delivery_note is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery note already exists")

    customer = customerRepository.get_customer_profile_by_id(db, new_note.customer_id)
    if customer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    if new_note.sales_order_id is not None:
        sales_order = soRepository.get_sales_order_by_id(db, new_note.sales_order_id)
        if sales_order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not found")
        if sales_order.status not in (soStatus.SUBMITTED.value, soStatus.PARTIAL.value):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order must be submitted or partially ordered")

    current_date = datetime.now(timezone.utc).date()
    if new_note.delivery_date.date() < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery date cannot be in the past")

    prepared_lines: list[dict] = []
    for line in new_note.lines:

        if new_note.sales_order_id is not None and line.sales_order_line_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Cannot implement Sales Order when Sales Order Line ID is missing")
        
        so_line = None
        if line.sales_order_line_id is not None:
            so_line = soRepository.get_sales_order_line_by_id(db, line.sales_order_line_id)
            if so_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Linked Sales Order Line ID is not found")
            if new_note.sales_order_id is not None and so_line.sales_order_id != new_note.sales_order_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order Line does not belong to the selected Sales Order")
            if new_note.sales_order_id is None and line.sales_order_line_id is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order Line ID cannot be implemented when Sales Order ID is missing")
            if so_line.item_id != line.item_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from the Sales Order Item ID")
            if so_line.uom_id != line.uom_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID differs from the Sales Order UOM ID")
            if so_line.quantity < line.quantity:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than Sales Order quantity")

        item = itemRepository.get_item_by_id(db, line.item_id)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
        if not item.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

        if line.warehouse_id is not None:
            warehouse = warehouseRepository.get_warehouse_by_id(db, line.warehouse_id)
            if warehouse is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
            if not warehouse.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")

        if line.quantity <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity must be positive")

        uom = uomRepository.get_uom_by_id(db, line.uom_id)
        if uom is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
        if not uom.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

        if line.conversion_factor <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion factor must be positive")

        if line.batch_id is not None:
            batch = trackingRepository.get_batch_number_by_id(db, line.batch_id)
            if batch is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not found")
            if batch.item_id != line.item_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from the Batch item ID")
            if batch.expiry_date.date() < current_date:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Batch ID is expired")
            if batch.status != BatchStatus.ACTIVE.value:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Batch status must be active")

        if line.serial_id is not None:
            serial = trackingRepository.get_serial_number_by_id(db, line.serial_id)
            if serial is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Serial ID is not found")
            if serial.item_id != line.item_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from the Serial item ID")
            if line.batch_id is not None and (serial.batch_id != line.batch_id):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Serial's batch differs from the Batch ID")

        stock_quantity = line.quantity * line.conversion_factor

        prepared_lines.append(
            {
                "sales_order_line_id": line.sales_order_line_id,
                "item_id": line.item_id,
                "warehouse_id": line.warehouse_id,
                "quantity": line.quantity,
                "uom_id": line.uom_id,
                "conversion_factor": line.conversion_factor,
                "stock_quantity": stock_quantity,
                "batch_id": line.batch_id,
                "serial_id": line.serial_id,
                "rejected_qty": None
            }
        )

    new_data = {
        "document_number": new_note.document_number,
        "customer_id": new_note.customer_id,
        "sales_order_id": new_note.sales_order_id,
        "delivery_date": new_note.delivery_date,
        "shipping_address": new_note.shipping_address,
        "status": Status.DRAFT.value,
        "delivery_status": DeliveryStatus.WAITING.value,
        "carrier_name": new_note.carrier_name,
        "tracking_number": new_note.tracking_number,
        "vehicle_number": new_note.vehicle_number,
        "remarks": new_note.remarks,
        "created_by": "System",
        "submitted_at": None
    }

    return repository.create_delivery_note(db, new_data, prepared_lines)

def submit_delivery_note(db: Session, note_id: int):
    note = repository.get_delivery_note_by_id(db, note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not found")

    if note.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft delivery notes can be submitted")

    if not note.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order must have at least one line")


    sales_order = None
    order_lines: dict[int, object] = {}

    if note.sales_order_id is not None:
        sales_order = soRepository.get_sales_order_by_id(db, note.sales_order_id)
        if sales_order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not found")
        if sales_order.status == soStatus.REJECTED.value:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order is rejected")
        if sales_order.status not in (soStatus.SUBMITTED.value, soStatus.PARTIAL.value):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order must be submitted or partial")
        order_lines = {ol.id: ol for ol in sales_order.lines}

    ordered_by_ol_id: dict[int, Decimal] = {}
    outgoing_rate_by_line_id: dict[int, Decimal] = {}

    for line in note.lines:
        if line.rejected_qty is None:
            line.rejected_qty = Decimal("0")

        line_outgoing_rate = Decimal("0")
        if line.sales_order_line_id is not None:
            if sales_order is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Header does not have a linked Sales Order")
            so_line = soRepository.get_sales_order_line_by_id(db, line.sales_order_line_id)
            if so_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Linked Sales Order Line is not found")
            if so_line.unit_price is not None:
                line_outgoing_rate = so_line.unit_price

            ordered_by_ol_id[so_line.id] = ordered_by_ol_id.get(so_line.id, Decimal("0")) + line.quantity

        outgoing_rate_by_line_id[line.id] = line_outgoing_rate

    if sales_order is not None and ordered_by_ol_id:
        all_ordered = all(
            ordered_by_ol_id.get(ol.id, Decimal("0")) >= ol.quantity
            for ol in sales_order.lines
        )
        sales_order.status = soStatus.FULFILLED.value if all_ordered else soStatus.PARTIAL.value

    for line in note.lines:
        if line.serial_id is not None:
            serial = trackingRepository.get_serial_number_by_id(db, line.serial_id)
            if serial is not None:
                serial.status = SerialStatus.SOLD.value

        if line.batch_id is not None:
            batch = trackingRepository.get_batch_number_by_id(db, line.batch_id)
            if batch is not None:
                batch.status = BatchStatus.SOLD.value

        if line.warehouse_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is required")

        stock_qty = Decimal(str(line.stock_quantity or 0))
        if stock_qty > Decimal("0"):
            rate = outgoing_rate_by_line_id.get(line.id, Decimal("0"))
            ledger_entry = StockLedgerCreate(
                item_id = line.item_id,
                batch_id = line.batch_id,
                serial_id=[line.serial_id] if line.serial_id is not None else None,
                warehouse_id = line.warehouse_id,
                quantity_delta = -int(stock_qty),
                incoming_rate = 0.0,
                outgoing_rate = float(rate),
                voucher_type = "Delivery Note",
                voucher_id = str(note.id),
                voucher_line_id = str(line.id)
            )
            slService.create_stock_ledger_entry(db, ledger_entry)
   
    note.status = Status.TO_BILL.value
    note.submitted_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(note)
    return note

def cancel_delivery_note(db: Session, note_id: int):
    note = repository.get_delivery_note_by_id(db, note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not found")

    if note.status == Status.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note is already cancelled")

    if not note.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note must have at least one line")

    for line in note.lines:
        stock_qty = Decimal(str(line.stock_quantity or 0))
        if stock_qty > Decimal("0"):
            reversal_entry = StockLedgerCreate(
                item_id = line.item_id,
                batch_id = line.batch_id,
                serial_id = [line.serial_id] if line.serial_id is not None else None,
                warehouse_id = line.warehouse_id,
                quantity_delta=int(stock_qty),
                incoming_rate=0.0,
                outgoing_rate=0.0,
            )
            slService.create_stock_ledger_entry(db, reversal_entry)

        if line.serial_id is not None:
            serial =  trackingRepository.get_serial_number_by_id(db, line.serial_id)
            if serial is not None:
                serial.status = SerialStatus.ACTIVE.value

        if line.batch_id is not None:
            batch = trackingRepository.get_batch_number_by_id(db, line.batch_id)
            if batch is not None:
                serial.status = BatchStatus.ACTIVE.value

    if note.sales_order_id is not None:
        sales_order = soRepository.get_sales_order_by_id(db, note.sales_order_id)
        if sales_order is not None and sales_order.status in (soStatus.FULFILLED.value, soStatus.PARTIAL.value):
            remaining_notes = [dn for dn in repository.get_delivery_notes_by_sales_order_id(db, sales_order.id) if dn.id != note.id and dn.status != Status.CANCELLED.value]
            if not remaining_notes:
                sales_order.status = soStatus.SUBMITTED.value
            else:
                sales_order.status = soStatus.PARTIAL.value

    note.status = Status.CANCELLED.value

    db.commit()
    db.refresh(note)
    return note

def update_delivery_note(db: Session, note_id: int, update_note: HeaderUpdate):
    note = repository.get_delivery_note_by_id(db, note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not fonud")

    if note.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft delivery notes can be edited")

    update_data = update_note.model_dump(exclude_unset=True)
    has_lines = update_data.pop("lines", None)
    for key, value in update_data.items():
        setattr(note, key, value)

    if note.customer_id is not None:
        customer = customerRepository.get_customer_profile_by_id(db, note.customer_id)
        if customer is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    if note.sales_order_id is not None:
        sales_order = soRepository.get_sales_order_by_id(db, note.sales_order_id)
        if sales_order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not found")
        if sales_order.status not in (soStatus.SUBMITTED.value, soStatus.PARTIAL.value):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order must be submitted or partial")

    current_date = datetime.now(timezone.utc).date()
    if note.delivery_date is not None and note.delivery_date.date() < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery date cannot be in the past")

    prepared_lines: list[dict] | None = None
    if has_lines is not None:
        if not has_lines and not update_note.lines:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery note must have at least one line")

        prepared_lines = []
        for line in update_note.lines:
            if (
                line.item_id is None
                or line.uom_id is None
                or line.warehouse_id is None
                or line.quantity is None
            ):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Missing fields are required")

            if note.sales_order_id is not None and line.sales_order_line_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order ID cannot be implemented when Sales Order Line ID is missing")

            so_line = None
            if line.sales_order_line_id is not None:
                so_line = soRepository.get_sales_order_line_by_id(db, line.sales_order_line_id)
                if so_line is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order Line ID is not found")
                if note.sales_order_id is not None and so_line.sales_order_id != note.sales_order_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales order Line does not belong to the selected Sales Order ID")
                if note.sales_order_id is None and line.sales_order_line_id is not None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order ID cannot be implemented when Sales Order ID is missing")
                if so_line.item_id != line.item_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from Sales Order item ID")
                if so_line.uom_id != line.uom_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID differs from Sales Order UOM ID")
                if so_line.quantity < line.quantity:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than Sales Order quantity")

            if line.item_id is not None:
                item = itemRepository.get_item_by_id(db, line.item_id)
                if item is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
                if not item.is_active:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

            if line.warehouse_id is not None:
                warehouse = warehouseRepository.get_warehouse_by_id(db, line.warehouse_id)
                if warehouse is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
                if not warehouse.is_active:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")

            if line.quantity is not None and line.quantity <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity must be positive")

            if line.uom_id is not None:
                uom = uomRepository.get_uom_by_id(db, line.uom_id)
                if uom is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
                if not uom.is_active:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

            if line.conversion_factor is not None and line.conversion_factor <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor must be positive")

            if line.batch_id is not None:
                batch = trackingRepository.get_batch_number_by_id(db, line.batch_id)
                if batch is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not found")
                if batch.item_id != line.batch_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from the Batch Item ID")
                if batch.expiry_date.date() < current_date:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Batch ID is expired")
                if batch.status != BatchStatus.ACTIVE.value:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Batch ID must be active")

            if line.serial_id is not None:
                serial = trackingRepository.get_serial_number_by_id(db, line.serial_id)
                if serial is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Serial ID is not found")
                if serial.item_id != line.item_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from Serial Item ID")
                if line.batch_id is not None and (serial.batch_id != line.batch_id):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Batch ID differs from Serial Batch ID")

            stock_qty = line.quantity * line.conversion_factor

            prepared_lines.append(
                {
                    "sales_order_line_id": line.sales_order_line_id,
                    "item_id": line.item_id,
                    "warehouse_id": line.warehouse_id,
                    "quantity": line.quantity,
                    "uom_id": line.uom_id,
                    "conversion_factor": line.conversion_factor,
                    "stock_quantity": stock_qty,
                    "batch_id": line.batch_id,
                    "serial_id": line.serial_id,
                    "rejected_qty": None
                }
            )

        return repository.update_delivery_note(db, note, prepared_lines)

def reject_delivery_note_quantity(db: Session, note_id: int, quantity: RejectQuantity):
    note = repository.get_delivery_note_by_id(db, note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not found")

    if note.status == Status.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note is cancelled")

    remarks = quantity.header.remarks.strip() if quantity.header and quantity.header.remarks else None
    if not remarks:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Put a valid reason to reject quantities")
  
    if quantity.rejected_qty is None or quantity.rejected_qty <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Rejected quantity must be greater than zero")

    line = next((l for l in note.lines if l.id == quantity.line_id), None)
    if line is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note must have at least one line")

    item = itemRepository.get_item_by_id(db, line.item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Invalid Item ID")
    if not item.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

    line_qty = line.quantity or 0
    if quantity.rejected_qty > line_qty:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity to reject is more than the Delivery Note quantity")

    note.remarks = remarks
    prev_rejected = line.rejected_qty or 0
    line.rejected_qty = quantity.rejected_qty
    rejected_delta = line.rejected_qty - prev_rejected

    if note.status == Status.TO_BILL.value and rejected_delta > Decimal("0"):
        reversal_entry = StockLedgerCreate(
            item_id=line.item_id,
            batch_id=line.batch_id,
            serial_id = [line.serial_id] if line.serial_id is not None else None,
            warehouse_id = line.warehouse_id,
            quantity_delta = int(rejected_delta),
            incoming_rate = 0.0,
            outgoing_rate = 0.0,
            voucher_type = "Delivery Note",
            voucher_id=str(note.id),
            voucher_line_id=str(line.id)
        )
        slService.create_stock_ledger_entry(db, reversal_entry)
    db.commit()
    db.refresh(note)
    return note

def create_sales_invoice_from_delivery_note(db: Session, note_id: int):
    note = repository.get_delivery_note_by_id(db, note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Delivery Note ID is not found")
    if not note.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Notet must at least have one line")
    if note.status not in (Status.TO_BILL.value or Status.PARTIALLY_BILLED.value):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note must be to bill or partially billed")

    order = None
    if note.sales_order_id is not None:
        order = soRepository.get_sales_order_by_id(db, note.sales_order_id)
        if order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Linked Sales Order ID is not found")

    lines: list[siLineCreate] = []
    has_any_so_line = False

    for line in note.lines:
        if line.sales_order_line_id is None:
            lines.append(
                siLineCreate(
                    sales_order_line_id=None,
                    delivery_note_line_id=line.id,
                    item_id=line.item_id,
                    description=None,
                    quantity=line.quantity,
                    uom_id=line.uom_id,
                    conversion_factor=line.conversion_factor,
                    unit_price=None,
                    discount_percentage=None,
                    discount_amount=None,
                    tax_rate=None
                )
            )
        else:
            if order is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery Note header is missing linked Sales Order ID")

            so_line = soRepository.get_sales_order_line_by_id(db, line.sales_order_line_id)
            if so_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Linked Sales Order Line ID is not found")

            has_any_so_line = True
            lines.append(
                siLineCreate(
                    sales_order_line_id=so_line.id,
                    delivery_note_line_id=line.id,
                    item_id=line.item_id,
                    description=so_line.description,
                    quantity=line.quantity,
                    uom_id=line.uom_id,
                    conversion_factor=line.conversion_factor,
                    unit_price=so_line.unit_price,
                    discount_percentage=None,
                    discount_amount=None,
                    tax_rate=so_line.tax_rate
                )
            )
    if order is not None:
        header_create = siHeaderCreate(
            document_number=note.document_number,
            customer_id=note.customer_id,
            sales_order_id=order.id,
            delivery_note_id=note.id,
            invoice_date=datetime.now(timezone.utc),
            currency_id=order.currency_id,
            price_list_id=order.price_list_id,
            payment_terms_id=order.payment_terms_id,
            billing_address=order.billing_address,
            status=siStatus.DRAFT.value,
            tax_rate=order.tax_rate,
            paid_amount=Decimal("0"),
            remarks = "Converted from Delivery Note and Sales Order" if has_any_so_line else "Converted from Delivery Note",
            lines = lines
        )
    else:
        header_create = siHeaderCreate(
            document_number=note.document_number,
            customer_id=note.customer_id,
            sales_order_id=None,
            delivery_note_id=note.id,
            invoice_date=datetime.now(timezone.utc),
            currency_id=None,
            price_list_id=None,
            payment_terms_id=None,
            billing_address=None,
            status=siStatus.DRAFT.value,
            tax_rate=Decimal("0"),
            paid_amount=Decimal("0"),
            remarks="Converted from Delivery Note",
            lines=lines
        )
    return siService.create_sales_invoice(db, header_create)