from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime, timezone
from app.purchasing.purchase_order.enums import Status
from app.purchasing.purchase_order import repository
from app.purchasing.purchase_order.schemas import HeaderUpdate, HeaderCreate
from app.systemadministration.suppliers import repository as suppRepository
from app.purchasing.quotations.supplier_quotation import repository as suppQuotationRepository
from app.purchasing.material_request import repository as materialRepository
from app.systemadministration.currencies import repository as CurrRepository
from app.purchasing.payment_terms import repository as PaymentTermRepository
from decimal import Decimal
from app.inventory.items import repository as ItemRepository
from app.systemadministration.uom import repository as UOMRepository
from app.inventory.warehouses import repository as warehouseRepository
from app.purchasing.material_request.enums import Status as mrStatus
from app.purchasing.quotations.supplier_quotation.enums import Status as sqStatus
from app.purchasing.supplier_item import repository as siRepository

def get_purchase_orders(db: Session):
    orders = repository.get_purchase_orders(db)
    if not orders:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No purchase orders were found")
    return orders

def get_purchase_order_by_id(db: Session, order_id: int):
    order = repository.get_purchase_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Order ID is not found")
    return order

def get_purchase_orders_by_item_id(db: Session, item_id: int):
    orders = repository.get_purchase_orders_by_item_id(db, item_id)
    if not orders:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item is not associated with purchase orders")
    return orders

def get_purchase_orders_by_warehouse_id(db: Session, warehouse_id: int):
    orders = repository.get_purchase_orders_by_warehouse_id(db, warehouse_id)
    if not orders:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse is not associated with purchase orders")
    return orders

def create_purchase_order(db: Session, new_order: HeaderCreate):
    existing_order = repository.get_purchase_order_by_document_number(db, new_order.document_number)
    if existing_order is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Order is already created")

    supplier = suppRepository.get_supplier_by_supplier_id(db, new_order.supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier ID is not found")

    supplier_quotation = None
    if new_order.supplier_quotation_id is not None:
        supplier_quotation = suppQuotationRepository.get_supplier_quotation_by_id(db, new_order.supplier_quotation_id)
        if supplier_quotation is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier Quotation ID is not found")
        if supplier_quotation.supplier_id != new_order.supplier_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Supplier quotation does not belong to the selected supplier")

    material_request = None
    if new_order.material_request_id is not None:
        material_request = materialRepository.get_material_request_by_id(db, new_order.material_request_id)
        if material_request is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Material Request ID is not found")
        
    currency = CurrRepository.get_currency_by_id(db, new_order.currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    payment_term = PaymentTermRepository.get_payment_term_by_id(db, new_order.payment_terms_id)
    if payment_term is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Term ID is not found")
    if not payment_term.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Payment Term ID is inactive")

    current_date = datetime.now(timezone.utc).date()
    if new_order.order_date.date() < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Order date can not be in the past")
    if new_order.schedule_date.date() < current_date or new_order.schedule_date.date() < new_order.order_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Schedule date can not be in the past or before order date")

    if new_order.tax_rate < Decimal("0") or new_order.tax_rate > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax rate can not be negative or higher than 100%")

    if new_order.freight_charge < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Freight Charge can not be negative")

    if not new_order.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Order must have at least one line")

    subtotal_amount = Decimal("0.00")
    total_discount_amount = Decimal("0.00")    
    total_tax_amount = Decimal("0.00")

    prepared_lines: list[dict] = []
    for line in new_order.lines:
        item = ItemRepository.get_item_by_id(db, line.item_id)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
        if not item.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

        uom = UOMRepository.get_uom_by_id(db, line.uom_id)
        if uom is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
        if not uom.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

        warehouse = warehouseRepository.get_warehouse_by_id(db, line.warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
        if not warehouse.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")

        if line.quantity <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity can not be zero or negative")

        supp_item = siRepository.get_supplier_item_by_supplier_and_item(db, supplier_id=new_order.supplier_id, item_id=line.item_id)
        if supp_item is not None and supp_item.minimum_order_qty is not None:
            if Decimal(str(line.quantity)) < Decimal(str(supp_item.minimum_order_qty)):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity for item is less than supplier minimum order quantity")

        if line.conversion_factor <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor can not be negative")

        if line.unit_price < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price can not be negative")

        expected_delivery = line.expected_delivery_date if line.expected_delivery_date is not None else new_order.schedule_date

        if expected_delivery.date() < current_date:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Expected Delivery date can not be in the past")

        if expected_delivery.date() > new_order.schedule_date.date():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Expected Delievry date can not be after schedule date")

        if expected_delivery.date() < new_order.order_date.date():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Expected delivery date can not be before order date")

        if line.discount_amount is not None and line.discount_amount < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount can not be negative")

        if line.discount_percentage is not None and (line.discount_percentage < Decimal("0") or line.discount_percentage > Decimal("100")):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage can not be negative or higher than 100%")

        if line.discount_percentage is not None and line.discount_amount is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Can not enter both discount percentage and discount amount")

        gross_amount = Decimal(line.quantity) * line.unit_price
        dsc_amount = Decimal("0.00")
        dsc_percentage: Decimal | None = None

        if line.discount_percentage is not None:
            dsc_amount = gross_amount * (line.discount_percentage/Decimal("100"))
            dsc_percentage = line.discount_percentage
        elif line.discount_amount is not None:
            dsc_amount = line.discount_amount
            dsc_percentage = (dsc_amount/gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")

        stock_qty = Decimal(line.quantity) * line.conversion_factor
        net_amount = gross_amount - dsc_amount
        tax_amount = net_amount * (new_order.tax_rate/Decimal("100"))
        line_total = net_amount + tax_amount
    
        subtotal_amount += gross_amount
        total_discount_amount += dsc_amount
        total_tax_amount += tax_amount

        prepared_lines.append(
            {
                "item_id": line.item_id,
                "uom_id": line.uom_id,
                "description": line.description or "",
                "quantity": line.quantity,
                "conversion_factor": line.conversion_factor,
                "stock_quantity": stock_qty,
                "unit_price": line.unit_price,
                "discount_percentage": dsc_percentage,
                "discount_amount": dsc_amount,
                "tax_amount": tax_amount,
                "line_total": line_total,
                "warehouse_id": line.warehouse_id,
                "expected_delivery_date": line.expected_delivery_date
            }
        )

    grand_total = subtotal_amount - total_discount_amount + total_tax_amount + new_order.freight_charge
    new_data = {
        "document_number": new_order.document_number,
        "supplier_id": new_order.supplier_id,
        "supplier_quotation_id": new_order.supplier_quotation_id,
        "material_request_id": new_order.material_request_id,
        "order_date": new_order.order_date,
        "schedule_date": new_order.schedule_date,
        "currency_id": new_order.currency_id,
        "payment_terms_id": new_order.payment_terms_id,
        "billing_address": new_order.billing_address,
        "shipping_address": new_order.shipping_address,
        "status": Status.DRAFT.value,
        "tax_rate": new_order.tax_rate,
        "freight_charge": new_order.freight_charge,
        "subtotal_amount": subtotal_amount,
        "total_discount_amount": total_discount_amount,
        "total_tax_amount": total_tax_amount,
        "grand_total": grand_total,
        "remarks": new_order.remarks
    }

    return repository.create_purchase_order(db, new_data, prepared_lines)

def submit_purchase_order(db: Session, order_id: int):
    order = repository.get_purchase_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Order ID is not found")

    if order.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft purchase orders can be submitted")

    material_request = None
    if order.material_request_id is not None:
        material_request = materialRepository.get_material_request_by_id(db, order.material_request_id)
        if material_request is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Material Request ID is not found")

    supplier_quotation = None
    if order.supplier_quotation_id is not None:
        supplier_quotation = suppQuotationRepository.get_supplier_quotation_by_id(db, order.supplier_quotation_id)
        if supplier_quotation is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Supplier Quotation ID is not found")

    if supplier_quotation is not None:
        sq_lines_by_id = {sq_line.id: sq_line for sq_line in supplier_quotation.lines}
        sq_lines_by_item = {sq_line.item_id: sq_line for sq_line in supplier_quotation.lines}

        for po_line in order.lines:
            matched_sq_line = (
                sq_lines_by_id.get(getattr(po_line, "supplier_quotation_line_id", None))
                or sq_lines_by_id.get(getattr(po_line, "supplier_quotation_lines_id", None))
                or sq_lines_by_item.get(po_line.item_id)
            )
            if matched_sq_line is not None:
                current_ordered = Decimal(getattr(matched_sq_line, "ordered_qty", None) or Decimal("0.00"))
                matched_sq_line.ordered_qty = current_ordered + Decimal(po_line.quantity)

        all_ordered = len(supplier_quotation.lines) > 0
        for sq_line in supplier_quotation.lines:
            ordered_qty = Decimal(getattr(sq_line, "ordered_qty", None) or Decimal("0.00"))
            if ordered_qty < Decimal(sq_line.quantity):
                all_ordered = False
                break

        supplier_quotation.status = (sqStatus.ORDERED.value if all_ordered else sqStatus.PARTIALLY_ORDERED.value)

    if material_request is not None:
        mr_lines_by_id = {mr_line.id: mr_line for mr_line in material_request.lines}
        mr_lines_by_item = {mr_line.item_id: mr_line for mr_line in material_request.lines}

        for po_line in order.lines:
            matched_mr_line = (
                mr_lines_by_id.get(getattr(po_line, "material_request_line_id", None))
                or mr_lines_by_id.get(getattr(po_line, "material_request_lines_id", None))
                or mr_lines_by_item.get(po_line.item_id)
            )
            if matched_mr_line is not None:
                current_ordered = Decimal(getattr(matched_mr_line, "ordered_qty", None) or Decimal("0.00"))
                matched_mr_line.ordered_qty = current_ordered + Decimal(po_line.quantity)

        all_ordered = len(material_request.lines) > 0
        for mr_line in material_request.lines:
            ordered_qty = Decimal(getattr(mr_line, "ordered_qty", None) or Decimal("0.00"))
            if ordered_qty < Decimal(mr_line.quantity):
                all_ordered = False
                break

        material_request.status = (mrStatus.ORDERED.value if all_ordered else mrStatus.PARTIALLY_ORDERED.value)

    for po_line in order.lines:
        supp_item = siRepository.get_supplier_item_by_supplier_and_item(db, supplier_id=order.supplier_id, item_id = po_line.item_id)
        if supp_item is not None:
            supp_item.last_purchase_price = Decimal(str(po_line.unit_price))
    order.status = Status.OPEN.value

    db.commit()
    db.refresh(order)
    if supplier_quotation is not None:
        db.refresh(supplier_quotation)
    if material_request is not None:
        db.refresh(material_request)
    return order

def cancel_purchase_order(db: Session, order_id: int):
    order = repository.get_purchase_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Order ID is not found")

    if order.status != Status.OPEN.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only submitted purchase invoices can be cancelled")

    order.status = Status.CANCELLED.value

    db.commit()
    db.refresh(order)
    return order

def update_purchase_order(db: Session , order_id: int, update_order: HeaderUpdate):
    order = repository.get_purchase_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Purchase Order ID is not found")

    if order.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Only draft purchase orders can be edited")

    update_data = update_order.model_dump(exclude_unset=True)
    new_lines = update_data.pop("lines", None)

    for key, value in update_data.items():
        setattr(order, key, value)

    if order.supplier_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Supplier ID is required")
    supplier = suppRepository.get_supplier_by_supplier_id(db, order.supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier ID is not found")

    supplier_quotation = None
    if order.supplier_quotation_id is not None:
        supplier_quotation = suppQuotationRepository.get_supplier_quotation_by_id(db, order.supplier_quotation_id)
        if supplier_quotation is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Supplier Quotation ID is not found")
        if supplier_quotation.supplier_id != order.supplier_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Supplier Quotation does not belong to the selected supplier")

    material_request = None
    if order.material_request_id is not None:
        material_request = materialRepository.get_material_request_by_id(db, order.material_request_id)
        if material_request is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Material Request ID is not found")

    currency = None
    if order.currency_id is not None:
        currency = CurrRepository.get_currency_by_id(db, order.currency_id)
        if currency is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
        if not currency.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    payment_term = None
    if order.payment_terms_id is not None:
        payment_term = PaymentTermRepository.get_payment_term_by_id(db, order.payment_terms_id)
        if payment_term is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Payment Term ID is not found")
        if not payment_term.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Payment Term ID is inactive")

    current_date = datetime.now(timezone.utc).date()
    order_date = order.order_date.date() if isinstance(order.order_date, datetime) else order.order_date
    schedule_date = order.schedule_date.date() if isinstance(order.schedule_date, datetime) else order.schedule_date

    if order_date is not None and order_date < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Order date cannot be in the past")
    if schedule_date is not None and (schedule_date < current_date or (order_date is not None and schedule_date < order_date)):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Schedule date can not be in the past or before order date")

    tax_rate = order.tax_rate if order.tax_rate is not None else Decimal("0.00")
    if tax_rate <= Decimal("0") or tax_rate > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax rate can not be negative or higher than 100%")

    freight_charge = order.freight_charge if order.freight_charge is not None else Decimal("0.00")
    if freight_charge <= Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Freight charge can not be negative")
    
    prepared_lines: list[dict] | None = None

    if new_lines is not None:
        if not new_lines or not update_order.lines:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Purchase Order must at least have one line")

        subtotal_amount = Decimal("0.00")
        total_discount_amount = Decimal("0.00")
        total_tax_amount = Decimal("0.00")
        prepared_lines = []

        for line in update_order.lines:
            if(
                line.item_id is None
                or line.uom_id is None
                or line.quantity is None
                or line.unit_price is None
                or line.warehouse_id is None
                or line.conversion_factor is None
            ):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Missing fields are required")

            item = ItemRepository.get_item_by_id(db, line.item_id)
            if item is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
            if not item.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

            uom = UOMRepository.get_uom_by_id(db, line.uom_id)
            if uom is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
            if not uom.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

            warehouse = warehouseRepository.get_warehouse_by_id(db, line.warehouse_id)
            if warehouse is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
            if not warehouse.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")

            if line.quantity <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity can not be zero or negative")

            supp_item = siRepository.get_supplier_item_by_supplier_and_item(db, supplier_id=order.supplier_id, item_id=line.item_id)
            if supp_item is not None and supp_item.minimum_order_qty is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity for item is less than supplier minimum order quantity")

            if line.conversion_factor <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor can not be negative")

            if line.unit_price < Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price can not be negative")

            if line.expected_delivery_date is None:
                line.expected_delivery_date = update_order.schedule_date

            if line.expected_delivery_date.date() < current_date:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Expected Delivery date can not be in the past")

            if line.expected_delivery_date.date() > update_order.schedule_date.date():
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Expected Delievry date can not be after schedule date")

            if line.expected_delivery_date.date() < update_order.order_date.date():
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Expected delivery date can not be before order date")

            gross_amount = Decimal(line.quantity) * line.unit_price
            dsc_amount = Decimal("0.00")
            dsc_percentage: Decimal | None = None

            if line.discount_percentage is not None:
                if line.discount_percentage < Decimal("0") or line.discount_percentage > Decimal("100"):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage can not be negative or higher than 100%")

            if line.discount_amount is not None:
                if line.discount_amount < Decimal("0"):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount can not be negative")

            if line.discount_percentage is not None:
                dsc_amount = gross_amount * (line.discount_percentage/Decimal("100"))
                dsc_percentage = line.discount_percentage
            elif line.discount_amount is not None:
                dsc_amount = line.discount_amount
                dsc_percentage = (dsc_amount/gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")

            stock_qty = Decimal(line.quantity) * Decimal(line.conversion_factor)
            net_amount = gross_amount - dsc_amount
            tax_amount = net_amount * (update_order.tax_rate/Decimal("100"))
            line_total = net_amount + tax_amount

            subtotal_amount += gross_amount
            total_discount_amount += dsc_amount
            total_tax_amount += tax_amount

            prepared_lines.append(
                {
                    "item_id": line.item_id,
                    "uom_id": line.uom_id,
                    "description": line.description,
                    "quantity": line.quantity,
                    "conversion_factor": line.conversion_factor,
                    "stock_quantity": stock_qty,
                    "unit_price": line.unit_price,
                    "discount_percentage": dsc_percentage,
                    "discount_amount": dsc_amount,
                    "tax_amount": tax_amount,
                    "line_total": line_total,
                    "warehouse_id": line.warehouse_id,
                    "expected_delivery_date": line.expected_delivery_date,
                }
            )

        order.subtotal_amount = subtotal_amount
        order.total_discount_amount = total_discount_amount
        order.total_tax_amount = total_tax_amount
        order.grand_total = subtotal_amount - total_discount_amount + total_tax_amount + update_order.freight_charge

    return repository.update_purchase_order(db, order, prepared_lines)