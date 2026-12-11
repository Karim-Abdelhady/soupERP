from app.purchasing.purchase_return import repository
from app.purchasing.purchase_return.enums import Status
from app.purchasing.purchase_return.schemas import HeaderCreate, HeaderUpdate
from app.purchasing.purchase_invoice import repository as piRepository
from app.purchasing.purchase_receipt import repository as prRepository
from app.systemadministration.suppliers import repository as suppRepository
from app.inventory.warehouses import repository as warehouseRepository
from app.inventory.tracking_items import repository as tiRepository
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime, timezone
from decimal import Decimal
from app.inventory.stock.stock_balance import repository as sbRepository
from app.purchasing.purchase_order import repository as poRepository
from app.inventory.stock.stock_ledger.schemas import StockLedgerCreate
from app.inventory.stock.stock_ledger import repository as slRepository
from app.purchasing.purchase_receipt.enums import Status as prStatus

def get_purchase_returns(db: Session):
    p_returns = repository.get_purchase_returns(db)
    if not p_returns:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Purchase Returns were found")
    return p_returns

def get_purchase_return_by_id(db: Session, return_id: int):
    p_return = repository.get_purchase_return_by_id(db, return_id)
    if p_return is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Return ID is not found")
    return p_return

def get_purchase_returns_by_item_id(db: Session, item_id: int):
    p_returns = repository.get_purchase_returns_by_item_id(db, item_id)
    if not p_returns:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not associated with Purchase Return")
    return p_returns

def get_purchase_returns_by_warehouse_id(db: Session, warehouse_id: int):
    p_returns = repository.get_purchase_returns_by_warehouse_id(db, warehouse_id)
    if not p_returns:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not associated with Purchase Return")
    return p_returns

def get_purchase_returns_by_receipt_id(db: Session, receipt_id: int):
    receipt = prRepository.get_purchase_receipt_by_id(db, receipt_id)
    if receipt is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase Receipt ID is not found")
    
    p_returns = repository.get_purchase_returns_by_receipt_id(db, receipt_id)
    if not p_returns:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt is not linked with a Purchase Return")
    return p_returns

def get_purchase_returns_by_invoice_id(db: Session, invoice_id: int):
    invoice = piRepository.get_purchase_invoice_by_id(db, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not found")
    
    p_returns = repository.get_purchase_returns_by_invoice_id(db, invoice_id)
    if not p_returns:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice is not linked with a Purchase Return")
    return p_returns

def create_purchase_return(db: Session, new_return: HeaderCreate):
    existing_return = repository.get_purchase_return_by_document_number(db, new_return.document_number)
    if existing_return is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return already exists")

    supplier = suppRepository.get_supplier_by_supplier_id(db, new_return.supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Suppleir ID is not found")

    receipt = prRepository.get_purchase_receipt_by_id(db, new_return.purchase_receipt_id)
    if receipt is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt ID is not found")

    invoice = None
    if new_return.purchase_invoice_id is not None:
        invoice = piRepository.get_purchase_invoice_by_id(db, new_return.purchase_invoice_id)
        if invoice is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not found")

    current_date = datetime.now(timezone.utc).date()
    if new_return.return_date.date() < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return date can not be in the past")

    if not new_return.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return must have at least one line")

    prepared_lines: list[dict] = []
    for line in new_return.lines:
        pr_line = None
        if line.purchase_receipt_line_id is not None:
            pr_line = prRepository.get_purchase_receipt_line_by_id(db, line.purchase_receipt_line_id)
            if pr_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt Line ID is not found")
            if new_return.purchase_receipt_id is not None and pr_line.purchase_receipt_id != new_return.purchase_receipt_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt Line does not belong to the select Purchase Receipt")

        if line.quantity <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Quantity must be positive")

        if pr_line is not None and line.quantity > Decimal(pr_line.accepted_quantity):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than purchase line accepted quantity")

        warehouse_id: int | None = None
        if line.warehouse_id is not None:
            warehouse = warehouseRepository.get_warehouse_by_id(db, line.warehouse_id)
            if warehouse is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
            if not warehouse.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")
            warehouse_id = warehouse.id
        else:
            warehouse_id = pr_line.warehouse_id

        batch_id: int | None = None
        if line.batch_id is not None:
            batch = tiRepository.get_batch_number_by_id(db, line.batch_id)
            if batch is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not found")
            batch_id = batch.id
        else:
            batch_id = pr_line.batch_id

        serial_id: int | None = None
        if line.serial_id is not None:
            serial = tiRepository.get_serial_number_by_id(db, line.serial_id)
            if serial is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Serial ID is not found")
            serial_id = serial.id
        else:
            serial_id = pr_line.serial_id

        stock_qty = Decimal(line.quantity) * pr_line.conversion_factor

        prepared_lines.append(
            {
                "item_id": pr_line.item_id if pr_line is not None else None,
                "warehouse_id": warehouse_id,
                "purchase_receipt_line_id": pr_line.id if pr_line is not None else None,
                "quantity": line.quantity,
                "uom_id": pr_line.uom_id if pr_line is not None else None,
                "conversion_factor": pr_line.conversion_factor if pr_line is not None else Decimal("1.00"),
                "stock_quantity": stock_qty,
                "unit_cost": pr_line.unit_price if pr_line is not None else Decimal("0.00"),
                "batch_id": batch_id,
                "serial_id": serial_id
            }
        )

    new_data = {
        "document_number": new_return.document_number,
        "supplier_id": new_return.supplier_id,
        "purchase_receipt_id": new_return.purchase_receipt_id,
        "purchase_invoice_id": new_return.purchase_invoice_id,
        "return_date": new_return.return_date,
        "reason": new_return.reason,
        "status": Status.DRAFT.value,
        "remarks": new_return.remarks
    }

    return repository.create_purchase_return(db, new_data, prepared_lines)

def submit_purchase_return(db: Session, return_id: int):
    p_return = repository.get_purchase_return_by_id(db, return_id)
    if p_return is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Return ID is not found")

    if p_return.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft purchase returns can be submitted")

    if not p_return.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "'Purchase Return must have at least one line")

    touched_receipt_ids: set[int] = set()

    for line in p_return.lines:
        pr_line = prRepository.get_purchase_receipt_line_by_id(db, line.purchase_receipt_line_id)
        if pr_line is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Linked Purchase Receipt Line is not found")

        return_qty = Decimal(line.quantity)
        if return_qty <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return quantity must be positive")

        accepted_qty = Decimal(pr_line.accepted_quantity)
        already_returned_qty = Decimal(getattr(pr_line, "returned_qty", None) or Decimal("0.00"))
        returnable_qty = accepted_qty - already_returned_qty

        if return_qty > returnable_qty:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return quantity exceeds retrunable quantity")

        if hasattr(pr_line, "returned_qty"):
            pr_line.returned_qty = already_returned_qty + return_qty
        touched_receipt_ids.add(pr_line.purchase_receipt_id)

        stock_qty = int(Decimal(line.stock_quantity))
        serial_ids = [line.serial_id] if line.serial_id is not None else None

        ledger_entry = StockLedgerCreate(
            item_id = line.item_id,
            batch_id = line.batch_id,
            serial_id = serial_ids,
            warehouse_id = line.warehouse_id,
            quantity_delta = -stock_qty,
            incoming_rate = 0.0,
            outgoing_rate = float(line.unit_cost),
            voucher_type = "Purchase Return",
            voucher_id = str(p_return.id),
            voucher_line_id=str(line.id)
        )
        slRepository.create_stock_ledger(db, ledger_entry.model_dump())

    if p_return.purchase_receipt_id is not None:
        touched_receipt_ids.add(p_return.purchase_receipt_id)

    for receipt_id in touched_receipt_ids:
        receipt = prRepository.get_purchase_receipt_by_id(db, receipt_id)
        if receipt is not None and receipt.lines:
            all_returned = True
            for pr_line in receipt.lines:
                line_accepted = Decimal(pr_line.accepted_quantity)
                line_returned = Decimal(getattr(pr_line, "returned_qty", None) or Decimal("0.00"))

                if line_returned < line_accepted:
                    all_returned = False
                    break

            receipt.status = prStatus.RETURNED.value if all_returned and hasattr(prStatus, "RETURNED") else prStatus.PARTIALLY_RETURNED.value

    p_return.status = Status.SUBMITTED.value

    db.commit()
    db.refresh(p_return)
    return p_return

def cancel_purchase_return(db: Session, return_id: int):
    p_return = repository.get_purchase_return_by_id(db, return_id)
    if p_return is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Return ID is not found")

    if p_return.status == Status.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return ID is already cancelled")

    if p_return.status != Status.SUBMITTED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only submitted purchase returns can be cancelled")

    touched_receipt_ids: set[int] = set()

    for line in p_return.lines:
        pr_line = prRepository.get_purchase_receipt_line_by_id(db, line.purchase_receipt_line_id)
        if pr_line is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Linked Purchase Receipt Line is not found")

        return_qty = Decimal(line.quantity)
        if hasattr(pr_line, "returned_qty"):
            current_returned = Decimal(getattr(pr_line, "returned_qty", None) or Decimal("0.00"))
            restored_qty = current_returned - return_qty
            if restored_qty < Decimal("0.00"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Returned quantity would be negative")
            pr_line.returned_qty = restored_qty

        touched_receipt_ids.add(pr_line.purchase_receipt_id)
        stock_qty = int(Decimal(line.stock_quantity))
        serial_ids = [line.serial_id] if line.serial_id is not None else None

        ledger_entry = StockLedgerCreate(
            item_id = line.item_id,
            batch_id = line.batch_id,
            serial_id=serial_ids,
            warehouse_id= line.warehouse_id,
            quantity_delta=stock_qty,
            incoming_rate = float(line.unit_cost),
            outgoing_rate = 0.0,
            voucher_type = "Purchase Return",
            voucher_id = str(p_return.id),
            voucher_line_id=str(line.id),
        )
        slRepository.create_stock_ledger(db, ledger_entry.model_dump())

    if p_return.purchase_receipt_id is not None:
        touched_receipt_ids.add(p_return.purchase_receipt_id)

    for receipt_id in touched_receipt_ids:
        receipt = prRepository.get_purchase_receipt_by_id(db, receipt_id)
        if receipt is not None and receipt.lines:
            any_returned = False
            all_returned = True
            for pr_line in receipt.lines:
                line_accepted = Decimal(pr_line.accepted_quantity)
                line_returned = Decimal(getattr(pr_line, "returned_qty", None) or Decimal("0.00"))

                if line_returned > Decimal("0.00"):
                    any_returned = True
                if line_returned < line_accepted:
                    all_returned = False

            if all_returned and hasattr(prStatus, "RETURNED"):
                receipt.status = prStatus.RETURNED.value
            elif any_returned:
                receipt.status = prStatus.PARTIALLY_RETURNED.value
            else:
                receipt.status = prStatus.TO_BILL.value if hasattr(prStatus, "BILLED") else prStatus.BILLED.value

    p_return.status = Status.CANCELLED.value

    db.commit()
    db.refresh(p_return)
    return p_return

def update_purchase_return(db: Session, return_id: int, update_return: HeaderUpdate):
    p_return = repository.get_purchase_return_by_id(db, return_id)
    if p_return is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Return ID is not found")

    if p_return.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft purchase retruns can be edited")

    update_data = update_return.model_dump(exclude_unset=True)
    new_lines = update_return.pop("lines", None)

    for key, value in update_data.items():
        setattr(p_return, key, value)

        supplier = suppRepository.get_supplier_by_supplier_id(db, update_return.supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Suppleir ID is not found")

    receipt = prRepository.get_purchase_receipt_by_id(db, update_return.purchase_receipt_id)
    if receipt is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt ID is not found")

    invoice = None
    if update_return.purchase_invoice_id is not None:
        invoice = piRepository.get_purchase_invoice_by_id(db, update_return.purchase_invoice_id)
        if invoice is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not found")

    current_date = datetime.now(timezone.utc).date()
    if update_return.return_date.date() < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return date can not be in the past")

    prepared_lines: list[dict] | None = None

    if new_lines is not None:
        if not new_lines:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return must have at least one line")

        for line in update_return.lines:
            if line.quantity is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Missing field is required")

        
            pr_line = None
            if line.purchase_receipt_line_id is not None:
                pr_line = prRepository.get_purchase_receipt_line_by_id(db, line.purchase_receipt_line_id)
                if pr_line is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt Line ID is not found")
                if update_return.purchase_receipt_id is not None and pr_line.purchase_receipt_id != update_return.purchase_receipt_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt Line does not belong to the select Purchase Receipt")

            if line.quantity <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Quantity must be positive")

            if pr_line is not None and line.quantity > Decimal(pr_line.accepted_quantity):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than purchase line accepted quantity")

            warehouse_id: int | None = None
            if line.warehouse_id is not None:
                warehouse = warehouseRepository.get_warehouse_by_id(db, line.warehouse_id)
                if warehouse is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
                if not warehouse.is_active:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")
                warehouse_id = warehouse.id
            else:
                warehouse_id = pr_line.warehouse_id

            batch_id: int | None = None
            if line.batch_id is not None:
                batch = tiRepository.get_batch_number_by_id(db, line.batch_id)
                if batch is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not found")
                batch_id = batch.id
            else:
                batch_id = pr_line.batch_id

            serial_id: int | None = None
            if line.serial_id is not None:
                serial = tiRepository.get_serial_number_by_id(db, line.serial_id)
                if serial is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Serial ID is not found")
                serial_id = serial.id
            else:
                serial_id = pr_line.serial_id

            stock_qty = Decimal(line.quantity) * pr_line.conversion_factor

            prepared_lines.append(
                {
                    "item_id": pr_line.item_id if pr_line is not None else None,
                    "warehouse_id": warehouse_id,
                    "purchase_receipt_line_id": pr_line.id if pr_line is not None else None,
                    "quantity": line.quantity,
                    "uom_id": pr_line.uom_id if pr_line is not None else None,
                    "conversion_factor": pr_line.conversion_factor if pr_line is not None else Decimal("1.00"),
                    "stock_quantity": stock_qty,
                    "unit_cost": pr_line.unit_price if pr_line is not None else Decimal("0.00"),
                    "batch_id": batch_id,
                    "serial_id": serial_id
                }
            )

    return repository.update_purchase_return(db, receipt, prepared_lines)
        