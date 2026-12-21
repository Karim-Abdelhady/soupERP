from sqlalchemy.orm import Session
from datetime import datetime, timezone
from fastapi import HTTPException, status
from app.purchasing.purchase_receipt import repository
from app.purchasing.purchase_receipt.schemas import HeaderCreate, HeaderUpdate
from app.inventory.warehouses import repository as WarehouseRepository
from app.purchasing.purchase_order import repository as PurchaseOrderRepository
from app.inventory.items import repository as ItemRepository
from app.systemadministration.uom import repository as UOMRepository
from app.inventory.tracking_items import repository as TrackRepository
from decimal import Decimal
from app.purchasing.purchase_receipt.enums import Status
from app.purchasing.purchase_order.enums import Status as poStatus
from app.inventory.stock.stock_ledger.schemas import StockLedgerCreate
from app.inventory.stock.stock_ledger import service as SLService
from app.inventory.tracking_items.enums import SerialStatus, BatchStatus

def get_purchase_receipts(db: Session):
    receipts = repository.get_purchase_receipts(db)
    if not receipts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Purchase Receipts were found")
    return receipts

def get_purchase_receipt_by_id(db: Session, receipt_id: int):
    receipt = repository.get_purchase_receipt_by_id(db, receipt_id)
    if receipt is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt ID is not found")
    return receipt

def get_purchase_receipts_by_item_id(db: Session, item_id: int):
    receipts = repository.get_purchase_receipts_by_item_id(db, item_id)
    if not receipts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not associated with any Purchase Receipt")
    return receipts

def get_purchase_receipts_by_warehouse_id( db: Session, warehouse_id: int):
    receipts = repository.get_purchase_receipts_by_warehouse_id(db, warehouse_id)
    if not receipts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not associated with any Purchase Receipt")
    return receipts

def get_purchase_receipt_by_batch_id(db: Session, batch_id: int):
    receipt = repository.get_purchase_receipt_by_batch_id(db, batch_id)
    if receipt is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not associated with Purchase Receipt")
    return receipt

def get_purchase_receipt_by_serial_id(db: Session, serial_id: int):
    receipt = repository.get_purchase_receipt_by_serial_id(db, serial_id)
    if receipt is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Serial ID is not associated with Purchase Receipt")
    return receipt

def create_purchase_receipt(db: Session, new_receipt: HeaderCreate):
    existing_receipt = repository.get_purchase_receipt_by_document_number(db, new_receipt.document_number)
    if existing_receipt is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase receipt already exists")

    current_date = datetime.now(timezone.utc).date()
    if new_receipt.receipt_date.date() < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Receipt date can not be in the past")

    if new_receipt.set_warehouse_id is not None:
        header_warehouse = WarehouseRepository.get_warehouse_by_id(db, new_receipt.set_warehouse_id)
        if header_warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
        if not header_warehouse.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")

    purchase_order = None
    if new_receipt.purchase_order_id is not None:
        purchase_order = PurchaseOrderRepository.get_purchase_order_by_id(db, new_receipt.purchase_order_id)
        if purchase_order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Order ID is not found")

    if not new_receipt.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt must have at least one line")

    seen_serial_ids: set[int] = set()
    prepared_lines: list[dict] = []
    for line in new_receipt.lines:
        item = ItemRepository.get_item_by_id(db, line.item_id)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
        if not item.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

        warehouse_id = line.warehouse_id if line.warehouse_id is not None else new_receipt.set_warehouse_id
        if warehouse_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is required")
        
        warehouse = WarehouseRepository.get_warehouse_by_id(db, warehouse_id)        
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
        if not warehouse.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")

        uom = UOMRepository.get_uom_by_id(db, line.uom_id)
        if uom is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
        if not uom.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

        if line.batch_id is not None:
            batch = TrackRepository.get_batch_number_by_id(db, line.batch_id)
            if batch is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not found")
            if batch.expiry_date is not None:
                expiry_date = batch.expiry_date.date() if isinstance(batch.expiry_date, datetime) else batch.expiry_date
                if expiry_date < current_date:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Batch ID is expired") 
            if batch.item_id != line.item_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID does not have a batch with that ID")

        if line.serial_id is not None:
            serial = TrackRepository.get_serial_number_by_id(db, line.serial_id)
            if serial is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Serial ID is not found")
            if serial.item_id != line.item_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID does not have a serial with that ID")
            if serial.batch_id != line.batch_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Serial ID does not belong to Batch ID")
            if line.received_quantity != Decimal("1"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity has to be only 1 since its a serialized item")
            if line.serial_id in seen_serial_ids:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Duplicate serial ID is not allowed")
            seen_serial_ids.add(line.serial_id)

        if new_receipt.purchase_order_id is not None and line.purchase_order_lines_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Order ID cannot be implemented when Purchase Order Line ID is missing")
        
        po_line = None
        if line.purchase_order_lines_id is not None:
            po_line = PurchaseOrderRepository.get_purchase_order_line_by_id(db, line.purchase_order_lines_id)
            if po_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Order Line is not found")
            if new_receipt.purchase_order_id is not None and po_line.purchase_order_id != new_receipt.purchase_order_id:
                raise HTTPException(status.HTTP_400_BAD_REQUEST, detail = "Purchase Order Line does not belong to the selected Purchase Order")
            if new_receipt.purchase_order_id is None and line.purchase_order_lines_id is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Header does not have a linked purchase order ")
            if line.item_id != po_line.item_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Order Line item ID is different than the Purchase Receipt Line item ID ")
            if line.received_quantity > po_line.quantity:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt Line received quantity is more than the Purchase Order Line quantity")

        if line.received_quantity <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Received quantity can not be negative or zero")
        if line.rejected_quantity < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Rejected quantity can not be negative")
        if line.rejected_quantity > line.received_quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Rejected quantity can not be more than the received quantity")

        if line.conversion_factor <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor can not be negative or zero")

        if line.unit_price is not None:
            if line.unit_price < Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit price can not beb negative")
            unit_price = line.unit_price
        elif po_line is not None:
            unit_price = Decimal(po_line.unit_price)
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price is required when not linked in purchase order line")
        
        accepted_qty = Decimal(line.received_quantity) - Decimal(line.rejected_quantity)
        stock_qty = accepted_qty * Decimal(line.conversion_factor)

        prepared_lines.append(
            {
                "purchase_order_lines_id": po_line.id if po_line is not None else None,
                "item_id": line.item_id,
                "warehouse_id": warehouse_id,
                "uom_id": line.uom_id,
                "conversion_factor": line.conversion_factor,
                "received_quantity": line.received_quantity,
                "rejected_quantity": line.rejected_quantity,
                "accepted_quantity": accepted_qty,
                "stock_quantity": stock_qty,
                "unit_price": unit_price,
                "batch_id": line.batch_id,
                "serial_id": line.serial_id,
            }
        )

    new_data = {
        "document_number": new_receipt.document_number,
        "purchase_order_id": new_receipt.purchase_order_id,
        "receipt_date": new_receipt.receipt_date,
        "status": Status.DRAFT.value,
        "set_warehouse_id": new_receipt.set_warehouse_id,
        "remarks": new_receipt.remarks
    }

    return repository.create_purchase_receipt(db, new_data, prepared_lines)

def submit_purhase_receipt(db: Session, receipt_id: int):
    purchase_receipt = repository.get_purchase_receipt_by_id(db, receipt_id)
    if purchase_receipt is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt ID is not found")

    if purchase_receipt.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft Purchase Receipt can be submitted")

    purchase_order = None
    if purchase_receipt.purchase_order_id is not None:
        purchase_order = PurchaseOrderRepository.get_purchase_order_by_id(db, purchase_receipt.purchase_order_id)
        if purchase_order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Order ID is not found")
        po_lines_by_id = {po_line.id: po_line for po_line in purchase_order.lines}
        for line in purchase_receipt.lines:
            matched_po_line = po_lines_by_id.get(line.purchase_order_lines_id)
            if matched_po_line is not None:
                current_received = Decimal(matched_po_line.received_qty or Decimal("0.00"))
                matched_po_line.received_qty = current_received + Decimal(line.accepted_quantity)
        all_received = len(purchase_order.lines) > 0 and all(Decimal(po_line.received_qty or Decimal("0.00")) >= Decimal(po_line.quantity)for po_line in purchase_order.lines)
        purchase_order.status = poStatus.RECEIVED.value if all_received else poStatus.PARTIAL_RECEIVED.value


    for line in purchase_receipt.lines:

        if line.serial_id is not None:
            serial_id = TrackRepository.get_serial_number_by_id(db, line.serial_id)
            serial_id.status = SerialStatus.INSTOCK.value

        if line.batch_id is not None:
            batch_id = TrackRepository.get_batch_number_by_id(db, line.batch_id)
            batch_id.status = BatchStatus.ISSUED.value

        if Decimal(line.stock_quantity) > Decimal("0"):
            ledger_entry = StockLedgerCreate(
                item_id=line.item_id,
                batch_id=line.batch_id,
                serial_id=[line.serial_id] if line.serial_id is not None else None,
                warehouse_id=line.warehouse_id,
                quantity_delta=int(Decimal(line.stock_quantity)),
                incoming_rate=float(line.unit_price),
                outgoing_rate=0.0,
                voucher_type="Purchase Receipt",
                voucher_id=str(purchase_receipt.id),
                voucher_line_id=str(line.id),
            )
            SLService.create_stock_ledger_entry(db, ledger_entry)

    purchase_receipt.status = Status.TO_BILL.value

    db.commit()
    db.refresh(purchase_receipt)
    if purchase_order is not None:
        db.refresh(purchase_order)
    return purchase_receipt

def cancel_purchase_receipt(db: Session, receipt_id: int):
    purchase_receipt = repository.get_purchase_receipt_by_id(db, receipt_id)
    if purchase_receipt is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Purchase Receipt ID is not found",
        )

    if purchase_receipt.status == Status.CANCELLED.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Purchase Receipt is already cancelled",
        )

    if purchase_receipt.status != Status.TO_BILL.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only submitted Purchase Receipt can be cancelled",
        )

    purchase_order = None
    if purchase_receipt.purchase_order_id is not None:
        purchase_order = PurchaseOrderRepository.get_purchase_order_by_id(
            db, purchase_receipt.purchase_order_id
        )
        if purchase_order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase Order ID is not found",
            )

        po_lines_by_id = {po_line.id: po_line for po_line in purchase_order.lines}
        for line in purchase_receipt.lines:
            matched_po_line = po_lines_by_id.get(line.purchase_order_lines_id)
            if matched_po_line is not None:
                current_received = Decimal(matched_po_line.received_qty or Decimal("0.00"))
                updated_received = current_received - Decimal(line.accepted_quantity)
                matched_po_line.received_qty = max(Decimal("0.00"), updated_received)

        any_received = any(
            Decimal(po_line.received_qty or Decimal("0.00")) > Decimal("0.00")
            for po_line in purchase_order.lines
        )
        all_received = len(purchase_order.lines) > 0 and all(
            Decimal(po_line.received_qty or Decimal("0.00")) >= Decimal(po_line.quantity)
            for po_line in purchase_order.lines
        )

        if all_received:
            purchase_order.status = poStatus.RECEIVED.value
        elif any_received:
            purchase_order.status = poStatus.PARTIAL_RECEIVED.value
        else:
            purchase_order.status = poStatus.SUBMITTED.value

    for line in purchase_receipt.lines:
        if Decimal(line.stock_quantity) > Decimal("0"):
            reversal_entry = StockLedgerCreate(
                item_id=line.item_id,
                batch_id=line.batch_id,
                serial_id=[line.serial_id] if line.serial_id is not None else None,
                warehouse_id=line.warehouse_id,
                quantity_delta=-int(Decimal(line.stock_quantity)),
                incoming_rate=0.0,
                outgoing_rate=float(line.unit_price),
                voucher_type="PurchaseReceipt",
                voucher_id=str(purchase_receipt.id),
                voucher_line_id=str(line.id),
            )
            SLService.create_stock_ledger_entry(db, reversal_entry)

    purchase_receipt.status = Status.CANCELLED.value

    db.commit()
    db.refresh(purchase_receipt)
    if purchase_order is not None:
        db.refresh(purchase_order)
    return purchase_receipt

def update_purchase_receipt(db: Session, receipt_id: int, update_receipt: HeaderUpdate):
    receipt = repository.get_purchase_receipt_by_id(db, receipt_id)
    if receipt is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt ID is not found")

    if receipt.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft purchase receipts can be edited")

    update_data = update_receipt.model_dump(exclude_unset=True)
    new_lines = update_data.pop("lines", None)

    for key, value in update_data.items():
        setattr(receipt, key, value)
    
    current_date = datetime.now(timezone.utc).date()
    if receipt.receipt_date is not None:
        receipt_date = receipt.receipt_date.date() if isinstance(receipt.receipt_date, datetime) else receipt.receipt_date
    if receipt_date < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Receipt date can not be in the past")

    if receipt.set_warehouse_id is not None:
        header_warehouse = WarehouseRepository.get_warehouse_by_id(db, receipt.set_warehouse_id)
        if header_warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
        if not header_warehouse.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")

    purchase_order = None
    if receipt.purchase_order_id is not None:
        purchase_order = PurchaseOrderRepository.get_purchase_order_by_id(db, receipt.purchase_order_id)
        if purchase_order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Order ID is not found")

    prepared_lines: list[dict] | None = None

    if new_lines is not None:
        if not new_lines:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt must at least have one line")

        seen_serial_ids: set[int] = set()
        prepared_lines = []

        for line in update_receipt.lines:
            if (
                line.item_id is None
                or line.uom_id is None
                or line.conversion_factor is None
                or line.rejected_quantity is None
                or line.received_quantity is None
            ):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Missing fields are required")

            item = ItemRepository.get_item_by_id(db, line.item_id)
            if item is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
            if not item.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

            warehouse_id = line.warehouse_id if line.warehouse_id is not None else receipt.set_warehouse_id
            if warehouse_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is required")
            
            warehouse = WarehouseRepository.get_warehouse_by_id(db, warehouse_id)        
            if warehouse is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
            if not warehouse.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")

            uom = UOMRepository.get_uom_by_id(db, line.uom_id)
            if uom is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
            if not uom.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

            if line.batch_id is not None:
                batch = TrackRepository.get_batch_number_by_id(db, line.batch_id)
                if batch is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not found")
                if batch.expiry_date is not None:
                    expiry_date = batch.expiry_date.date() if isinstance(batch.expiry_date, datetime) else batch.expiry_date
                    if expiry_date < current_date:
                        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Batch ID is expired")
                if batch.item_id != line.item_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID does not have a batch with that ID")

            if line.serial_id is not None:
                serial = TrackRepository.get_serial_number_by_id(db, line.serial_id)
                if serial is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Serial ID is not found")
                if serial.item_id != line.item_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID does not have a serial with that ID")
                if serial.batch_id != line.batch_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Serial ID does not belong to Batch ID")
                if Decimal(line.received_quantity) != Decimal("1"):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity has to be only 1 since its a serialized item")
                if line.serial_id in seen_serial_ids:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Duplicate Serial ID is not allowed")
                seen_serial_ids.add(line.serial_id)

            if receipt.purchase_order_id is not None and line.purchase_order_lines_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Order ID cannot be implemented when Purchase Order Line ID is missing")

            po_line = None
            if line.purchase_order_lines_id is not None:
                po_line = PurchaseOrderRepository.get_purchase_order_line_by_id(db, line.purchase_order_lines_id)
                if po_line is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Order Line is not found")
                if receipt.purchase_order_id is not None and po_line.purchase_order_id != receipt.purchase_order_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Order Line does not belong to the selected Purchase Order")
                if receipt.purchase_order_id is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Header does not have a linked purchase order")
                if line.item_id != po_line.item_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Order Line ID is different from the Purchase Receipt Line ID")
                if Decimal(line.received_quantity) > Decimal(po_line.quantity):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt Line received quantity is more than the Purchase Order Line quantity")
                

            if line.received_quantity <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Received quantity can not be negative or zero")
            if line.rejected_quantity < Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Rejected quantity can not be negative")
            if line.rejected_quantity > line.received_quantity:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Rejected quantity can not be more than the received quantity")

            if line.conversion_factor <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor can not be negative or zero")

            if line.unit_price is not None:
                if line.unit_price < Decimal("0"):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit price can not beb negative")
                unit_price = line.unit_price
            elif po_line is not None:
                unit_price = Decimal(po_line.unit_price)
            else:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price is required when not linked in purchase order line")
            
            accepted_qty = Decimal(line.received_quantity) - Decimal(line.rejected_quantity)
            stock_qty = accepted_qty * Decimal(line.conversion_factor)

            prepared_lines.append(
                {
                    "purchase_order_lines_id": po_line.id if po_line is not None else None,
                    "item_id": line.item_id,
                    "warehouse_id": warehouse_id,
                    "uom_id": line.uom_id,
                    "conversion_factor": line.conversion_factor,
                    "received_quantity": line.received_quantity,
                    "rejected_quantity": line.rejected_quantity,
                    "accepted_quantity": accepted_qty,
                    "stock_quantity": stock_qty,
                    "unit_price": unit_price,
                    "batch_id": line.batch_id,
                    "serial_id": line.serial_id,
                }
            )

    return repository.update_purchase_receipt(db, receipt, prepared_lines)