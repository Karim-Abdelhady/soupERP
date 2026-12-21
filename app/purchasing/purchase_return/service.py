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

from app.inventory.stock.stock_ledger.schemas import StockLedgerCreate
from app.inventory.stock.stock_ledger import service as slService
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

    receipt = None
    if new_return.purchase_receipt_id is not None:
        receipt = prRepository.get_purchase_receipt_by_id(db, new_return.purchase_receipt_id)
        if receipt is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt ID is not found")
    

    invoice = None
    if new_return.purchase_invoice_id is not None:
        invoice = piRepository.get_purchase_invoice_by_id(db, new_return.purchase_invoice_id)
        if invoice is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not found")
        if new_return.supplier_id != invoice.supplier_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Supplier ID differs from Purchase Invoice Supplier ID")

    if invoice is not None and receipt is not None:
        if invoice.purchase_receipt_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice is not linked to any Purchase Receipt")
        if invoice.purchase_receipt_id != receipt.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice is not connected to the specified Purchase Receipt")

    if new_return.purchase_receipt_id is None and new_return.purchase_invoice_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "At least Purchase Invoice or Purchase Receipt must be choosen")

    current_date = datetime.now(timezone.utc).date()
    if new_return.return_date.date() < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return date can not be in the past")

    if not new_return.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return must have at least one line")

    prepared_lines: list[dict] = []
    for line in new_return.lines:
        if new_return.purchase_receipt_id is not None and line.purchase_receipt_line_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Purchase Receipt ID cannot be implemented when Purchase Receipt Line ID is missing")
        if new_return.purchase_invoice_id is not None and line.purchase_invoice_line_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Purchase Invoice ID cannot be implemented when Purchase Invoice Line ID is missing")

        if line.quantity <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quantity must be positive")

        pr_line = None
        if line.purchase_receipt_line_id is not None:
            if new_return.purchase_receipt_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Purchase Receipt Line ID cannot be implemented when Purchase Receipt ID is missing")
            pr_line = prRepository.get_purchase_receipt_line_by_id(db, line.purchase_receipt_line_id)
            if pr_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase Receipt Line ID is not found")
            if pr_line.purchase_receipt_id != new_return.purchase_receipt_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Purchase Receipt Line does not belong to the selected Purchase Receipt")
            if Decimal(line.quantity) > Decimal(pr_line.accepted_quantity):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Purchase Return Line quantity exceeds the purchase receipt accepted quantity")
            if line.batch_id is not None and line.batch_id != pr_line.batch_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Purchase Return Line batch ID is not the same as Purchase Receipt Line batch ID")
            if line.serial_id is not None and line.serial_id != pr_line.serial_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Purchase Return Line serial ID is not the same as Purchase Receipt Line serial ID")
            if pr_line.batch_id is not None and line.batch_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return Line is missing a Batch ID that is conneted to Purchase Receipt Line")

        pi_line = None
        if line.purchase_invoice_line_id is not None:
            if new_return.purchase_invoice_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Purchase Invoice Line ID cannot be implemented when Purchase Invoice ID is missing")
            pi_line = piRepository.get_purchase_invoice_line_by_id(db, line.purchase_invoice_line_id)
            if pi_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase Invoice Line ID is not found")
            if pi_line.purchase_invoice_id != new_return.purchase_invoice_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Purchase Invoice Line does not belong to the selected Purchase Invoice")
            if Decimal(line.quantity) > Decimal(pi_line.quantity):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Purchase Return quantity exceeds the purchase invoice quantity")

        if pr_line is None and pi_line is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Each return line must reference a Purchase Receipt line or Purchase Invoice line")

        if pr_line is not None and pi_line is not None and pr_line.item_id != pi_line.item_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Purchase Receipt Line and Purchase Invoice Line must reference the same item")

        if line.purchase_receipt_line_id is None and (line.batch_id is not None or line.serial_id is not None):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Batch ID and/or Serial ID is only allowed when Purchase Receipt Line ID is provided")
        
        warehouse_id: int | None = None
        if line.warehouse_id is not None:
            warehouse = warehouseRepository.get_warehouse_by_id(db, line.warehouse_id)
            if warehouse is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
            if not warehouse.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")
            warehouse_id = warehouse.id
        else:
            warehouse_id = getattr(pr_line, "warehouse_id", None) or getattr(pi_line, "warehouse_id", None)

        batch_id: int | None = None
        if line.batch_id is not None:
            batch = tiRepository.get_batch_number_by_id(db, line.batch_id)
            if batch is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Batch ID is not found")
            batch_id = batch.id
        else:
            batch_id = pr_line.batch_id if pr_line is not None else None

        serial_id: int | None = None
        if line.serial_id is not None:
            serial = tiRepository.get_serial_number_by_id(db, line.serial_id)
            if serial is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Serial ID is not found")
            serial_id = serial.id
        else:
            serial_id = pr_line.serial_id if pr_line is not None else None

        source_line = pr_line if pr_line is not None else pi_line
        item_id = source_line.item_id
        uom_id = pr_line.uom_id if pr_line is not None else getattr(pi_line, "uom_id", None)

        if pr_line is not None:
            conversion_factor = pr_line.conversion_factor or Decimal("1")
            stock_qty = Decimal(line.quantity) * conversion_factor
            unit_cost = pr_line.unit_price if getattr(pr_line, "unit_price", None) is not None else Decimal("0.00")
        else:
            conversion_factor = getattr(pi_line, "conversion_factor", None) or Decimal("1")
            stock_qty = Decimal("0")
            unit_cost = getattr(pi_line, "unit_price", None) if getattr(pi_line, "unit_price", None) is not None else Decimal("0.00") 

        prepared_lines.append(
            {
                "item_id": item_id,
                "warehouse_id": warehouse_id,
                "purchase_receipt_line_id": pr_line.id if pr_line is not None else None,
                "purchase_invoice_line_id": pi_line.id if pi_line is not None else None,
                "quantity": line.quantity,
                "uom_id": uom_id,
                "conversion_factor": conversion_factor,
                "stock_quantity": stock_qty,
                "unit_cost": unit_cost,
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
        return_qty = Decimal(line.quantity)
        if return_qty <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return quantity must be positive")

        if line.purchase_receipt_line_id is None and line.purchase_invoice_line_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return line must reference a Purchase Receipt Line or Purchase Invoice Line")

        pr_line = None
        if line.purchase_receipt_line_id is not None:
            pr_line = prRepository.get_purchase_receipt_line_by_id(db, line.purchase_receipt_line_id)
            if pr_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt Line ID is not found")
            
            accepted_qty = Decimal(pr_line.accepted_quantity)
            already_returned_qty = Decimal(getattr(pr_line, "returned_qty", None) or Decimal("0.00"))
            returnable_qty = accepted_qty - already_returned_qty

            if return_qty > returnable_qty:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return quantity exceeds retrunable quantity")

            if hasattr(pr_line, "returned_qty"):
                pr_line.returned_qty = already_returned_qty + return_qty
            touched_receipt_ids.add(pr_line.purchase_receipt_id)

        if line.purchase_invoice_line_id is not None:
            pi_line = piRepository.get_purchase_invoice_line_by_id(db, line.purchase_invoice_line_id)
            if pi_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice Line ID is not found")

            billed_qty = Decimal(pi_line.quantity)
            already_billed_returned = Decimal(getattr(pi_line, "returned_qty", None) or Decimal("0.00"))
            if return_qty > (billed_qty - already_billed_returned):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return Quantity exceeds billed returnable quantity")
            if hasattr(pi_line, "returned_qty"):
                pi_line.returned_qty = already_billed_returned + return_qty

        stock_qty = int(Decimal(line.stock_quantity or Decimal("0")))
        if pr_line is not None and stock_qty > 0:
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
            slService.create_stock_ledger_entry(db, ledger_entry)

    if p_return.purchase_receipt_id is not None:
        touched_receipt_ids.add(p_return.purchase_receipt_id)

    for receipt_id in touched_receipt_ids:
        receipt = prRepository.get_purchase_receipt_by_id(db, receipt_id)
        if receipt is not None and receipt.lines:
            all_returned = all(
                Decimal(getattr(pr_line, "returned_qty", None) or Decimal("0.00")) >= Decimal(pr_line.accepted_quantity)
                for pr_line in receipt.lines
            )
            if all_returned and hasattr(prStatus, "RETURNED"):
                receipt.status = prStatus.RETURNED.value
            else:
                receipt.status = prStatus.PARTIALLY_RETURNED.VALUE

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
        return_qty = Decimal(line.quantity)
        pr_line = None

        if line.purchase_receipt_line_id is not None:
            pr_line = prRepository.get_purchase_receipt_line_by_id(db, line.purchase_receipt_line_id)
            if pr_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt Line ID is not found")

            if hasattr(pr_line, "returned_qty"):
                current_returned = Decimal(getattr(pr_line, "returned_qty", None) or Decimal("0.00"))
                restored_qty = current_returned - return_qty
                if restored_qty < Decimal("0.00"):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Returned quantity would be negative")
                pr_line.returned_qty = restored_qty

            touched_receipt_ids.add(pr_line.purchase_receipt_id)

        if line.purchase_invoice_line_id is not None:
            pi_line = piRepository.get_purchase_invoice_line_by_id(db, line.purchase_invoice_line_id)
            if pi_line is not None and hasattr(pi_line, "returned_qty"):
                current_billed_returned = Decimal(getattr(pi_line, "returned_qty", None) or Decimal("0.00"))
                restored_billed = current_billed_returned - return_qty
                if restored_billed < Decimal("0.00"):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Billed returned quantity would be negative")
                pi_line.returned_qty = restored_billed

        stock_qty = int(Decimal(line.stock_quantity or Decimal("0")))

        if pr_line is not None and stock_qty > 0:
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
            slService.create_stock_ledger_entry(db, ledger_entry)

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
    new_lines = update_data.pop("lines", None)

    for key, value in update_data.items():
        setattr(p_return, key, value)

    if p_return.supplier_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Supplier ID is required")
    supplier = suppRepository.get_supplier_by_supplier_id(db, p_return.supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Suppleir ID is not found")

    receipt = None
    if p_return.purchase_receipt_id is not None:
        receipt = prRepository.get_purchase_receipt_by_id(db, p_return.purchase_receipt_id)
        if receipt is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt ID is not found")

    invoice = None
    if p_return.purchase_invoice_id is not None:
        invoice = piRepository.get_purchase_invoice_by_id(db, p_return.purchase_invoice_id)
        if invoice is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Invoice ID is not found")
        if p_return.supplier_id != invoice.supplier_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Supplier ID differs from Purchase Invoice ID")

    if invoice is not None and receipt is not None:
        if invoice.purchase_receipt_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice is not linked to any Purchase Receipt")
        if invoice.purchase_receipt_id != receipt.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice is not connected to the specified Purchase Receipt")

    if p_return.purchase_receipt_id is None and p_return.purchase_invoice_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "At least Purchase Invoice or Purchase Receipt must be chosen")

    current_date = datetime.now(timezone.utc).date()
    if p_return.return_date is not None:
        return_date = p_return.return_date.date() if isinstance(p_return.return_date, datetime) else p_return.return_date
        if return_date < current_date:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Return date can not be in the past")

    prepared_lines: list[dict] | None = None

    if new_lines is not None:
        if not new_lines or not update_return.lines:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return must have at least one line")

        prepared_lines = []

        for line in update_return.lines:
            if line.quantity is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Missing field is required")

            if p_return.purchase_receipt_id is not None and line.purchase_receipt_line_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt ID cannot be implemented when Purchase Receipt Line ID is missing")
            if p_return.purchase_invoice_id is not None and line.purchase_invoice_line_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice ID cannot be implemented when Purchase Invoice Line ID is missing")

            if line.quantity <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quantity must be positive")
            
            pr_line = None
            if line.purchase_receipt_line_id is not None:
                pr_line = prRepository.get_purchase_receipt_line_by_id(db, line.purchase_receipt_line_id)
                if pr_line is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Receipt Line ID is not found")
                if p_return.purchase_receipt_id is not None and pr_line.purchase_receipt_id != p_return.purchase_receipt_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt Line does not belong to the select Purchase Receipt")
                if p_return.purchase_receipt_id is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt Line ID cannot be implemented when Purchase Receipt ID is missing")
                if line.quantity > pr_line.accepted_quantity:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return Line quantity exceeds the purchase receipt accepted quantity")
                if line.batch_id is not None and line.batch_id != pr_line.batch_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return Line batch ID is not the same as the Purchase Receipt Line batch ID")
                if line.serial_id is not None and line.serial_id != pr_line.serial_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return Line serial ID is not the same as the Purchase Receipt Line serial ID")
                if pr_line.batch_id is not None and line.batch_id is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return Line is missing a Batch ID that is connected to Purchase Receipt Line")
                
            pi_line = None
            if line.purchase_invoice_line_id is not None:
                if p_return.purchase_invoice_id is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice Line ID cannot be implemented when Purchase Invoice ID is missing")
                pi_line = piRepository.get_purchase_invoice_line_by_id(db, line.purchase_invoice_line_id)
                if pi_line is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice Line ID is not found")
                if pi_line.purchase_invoice_id != p_return.purchase_invoice_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Invoice Line does not belong to the selected Purchase Invoice")
                if line.quantity > pi_line.quantity:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Return quantity exceeds the purchase invoice quantity")

            if pr_line is None and pi_line is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Each return line must referece a Purchase Receipt line or Purchase Invoice line")

            if pr_line is None and pi_line is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Each return line must refrence a purchase receipt line or purchase invoice line")

            if pr_line is not None and pi_line is not None and pr_line.item_id != pi_line.item_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Receipt Line and Purchase Invoice Line must reference the same item")

            if line.purchase_receipt_line_id is None and (line.batch_id is not None or line.serial_id is not None):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Batch ID and/or Serial ID is only allowed when Purchase Receipt Line ID is provided")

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
                batch_id = pr_line.batch_id if pr_line is not None else None

            serial_id: int | None = None
            if line.serial_id is not None:
                serial = tiRepository.get_serial_number_by_id(db, line.serial_id)
                if serial is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Serial ID is not found")
                serial_id = serial.id
            else:
                serial_id = pr_line.serial_id if pr_line is not None else None

            source_line = pr_line if pr_line is not None else pi_line
            item_id = source_line.item_id
            uom_id = pr_line.uom_id if pr_line is not None else getattr(pi_line, "uom_id", None)

            if pr_line is not None:
                conversion_factor = pr_line.conversion_factor or Decimal("1")
                stock_qty = Decimal(line.quantity) * conversion_factor
                unit_cost = pr_line.unit_price if getattr(pr_line, "unit_price", None) is not None else Decimal("0.00")
            else:
                conversion_factor = getattr(pi_line, "conversion_factor", None) or Decimal("1")
                stock_qty = Decimal("0")
                unit_cost = getattr(pi_line, "unit_price", None) if getattr(pi_line, "unit_price", None) is not None else Decimal("0.00")

            prepared_lines.append(
                {
                    "item_id": item_id,
                    "warehouse_id": warehouse_id,
                    "purchase_receipt_line_id": pr_line.id if pr_line is not None else None,
                    "purchase_invoice_line_id": pi_line.id if pi_line is not None else None,
                    "quantity": line.quantity,
                    "uom_id": uom_id,
                    "conversion_factor": conversion_factor,
                    "stock_quantity": stock_qty,
                    "unit_cost": unit_cost,
                    "batch_id": batch_id,
                    "serial_id": serial_id
                }
            )

    return repository.update_purchase_return(db, p_return, prepared_lines)
        