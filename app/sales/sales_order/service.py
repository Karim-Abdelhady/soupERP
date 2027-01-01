from app.sales.sales_order.enums import Status
from app.sales.sales_quotation.enums import Status as sqStatus
from app.sales.sales_order.schemas import HeaderCreate, HeaderUpdate
from sqlalchemy.orm import Session
from app.sales.sales_order import repository
from app.systemadministration.customers import repository as customerRepository
from app.sales.sales_quotation import repository as sqRepository
from app.systemadministration.currencies import repository as currencyRepository
from app.sales.sales_payment_terms import repository as sptRepository
from app.inventory.items import repository as itemRepository
from app.systemadministration.uom import repository as uomRepository
from app.inventory.warehouses import repository as warehouseRepository
from fastapi import HTTPException, status
from datetime import datetime, timezone
from decimal import Decimal
from app.sales.price_lists import repository as plRepository
from app.sales.delivery_note.schemas import LineCreate as dnLineCreate
from app.sales.delivery_note.schemas import HeaderCreate as dnHeaderCreate
from app.sales.delivery_note.enums import Status as dnStatus
from app.sales.delivery_note import service as dnService
from app.sales.sales_invoices.schemas import LineCreate as siLineCreate
from app.sales.sales_invoices.schemas import HeaderCreate as siHeaderCreate
from app.sales.sales_invoices.enums import Status as siStatus
from app.sales.sales_invoices import service as siService
from app.sales.sales_pricing_history import repository as cptRepository

def get_sales_orders(db: Session):
    orders = repository.get_sales_orders(db)
    if not orders:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No Sales Orders were found")
    return orders

def get_sales_order_by_id(db: Session, order_id:int):
    order = repository.get_sales_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Order ID is not found")
    return order

def get_sales_orders_by_customer_id(db: Session, customer_id: int):
    orders = repository.get_sales_orders_by_customer_id(db, customer_id)
    if not orders:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID does not have a Sales Order")
    return orders

def get_sales_orders_by_sales_quotation_id(db: Session, quotation_id: int):
    orders = repository.get_sales_orders_by_sales_quotation_id(db, quotation_id)
    if not orders:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Quotation ID is not linked with a Sales Order")
    return orders

def get_sales_orders_by_item_id(db: Session, item_id: int):
    orders = repository.get_sales_orders_by_item_id(db, item_id)
    if not orders:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID does not have a Sales Order")
    return orders

def get_sales_orders_by_warehouse_id(db: Session, warehouse_id:int):
    orders = repository.get_sales_orders_by_warehouse_id(db, warehouse_id)
    if not orders:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not linked with a Sales Order")
    return orders

def create_sales_order(db: Session, new_order: HeaderCreate):
    existing_order = repository.get_sales_order_by_document_number(db, new_order.document_number)
    if existing_order is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order already exists")

    customer = customerRepository.get_customer_profile_by_id(db, new_order.customer_id)
    if customer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    if new_order.price_list_id is not None:
        price_list = plRepository.get_price_list_by_id(db, new_order.price_list_id)
        if price_list is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
        if not price_list.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List ID is inactive")

    current_date = datetime.now(timezone.utc).date()
    if new_order.sales_quotation_id is not None:
        sales_quotation = sqRepository.get_sales_quotation_by_id(db, new_order.sales_quotation_id)
        if sales_quotation is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Quotation ID is not found")
        if sales_quotation.valid_until.date() < current_date:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation ID is expired")


    if new_order.delivery_date.date() < current_date or new_order.delivery_date.date() < new_order.order_date.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery date cannot be before order date or be in the past")

    currency = currencyRepository.get_currency_by_id(db, new_order.currency_id)
    if currency is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
    if not currency.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    payment_terms = sptRepository.get_payment_term_by_id(db, new_order.payment_terms_id)
    if payment_terms is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Terms ID is not found")
    if not payment_terms.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Terms ID is inactive")

    if new_order.tax_rate < Decimal("0") or new_order.tax_rate > Decimal("100"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax Rate must be between 0 and 100")

    subtotal_amount = Decimal("0")
    total_discount_amount = Decimal("0")
    total_tax_amount = Decimal("0")

    prepared_lines: list[dict] = []

    for line in new_order.lines:

        if new_order.sales_quotation_id is not None and line.sales_quotation_line_id is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation ID cannot be implemented when Sales Quotation Line ID is missing")

        sq_line = None
        if line.sales_quotation_line_id is not None:
            sq_line = sqRepository.get_sales_quotation_by_line_id(db, line.sales_quotation_line_id)
            if sq_line is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Linked Sales Quotation Line ID is not found")
            if new_order.sales_quotation_id is not None and sq_line.quotation_id != new_order.sales_quotation_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation Line does not belong to the selected Sales Quotation")
            if new_order.sales_quotation_id is None and line.sales_quotation_line_id is not None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Header does not have a linked sales quotation")
            if line.quantity > sq_line.quantity:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than Sales Quotation quantity")
            if line.item_id != sq_line.item_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from Sales Quotation Item ID")
            if line.uom_id != sq_line.uom_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID differs from the Sales Quotation UOM ID")
            if line.conversion_factor != sq_line.conversion_factor:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor differs from the Sales Quotation Conversion Factor")

        item = itemRepository.get_item_by_id(db, line.item_id)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
        if not item.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

        if line.quantity <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity must be positive")

        uom = uomRepository.get_uom_by_id(db, line.uom_id)
        if uom is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
        if not uom.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

        if line.conversion_factor <= Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion Factor must be positive")
                    
        cpt_price = cptRepository.resolve_unit_price_from_cip(db, customer_id=new_order.customer_id, item_id=line.item_id, currency_id=new_order.currency_id, uom_id=line.uom_id, min_quantity=line.quantity, as_of= new_order.order_date or datetime.now(timezone.utc))
        if cpt_price is not None:
            unit_price = cpt_price.unit_price
        elif new_order.price_list_id is not None:
            item_price = plRepository.resolve_item_price(db, item_id=line.item_id, price_list_id=new_order.price_list_id, uom_id=line.uom_id, quantity = line.quantity, as_of= new_order.order_date or datetime.now(timezone.utc))
            if item_price is not None:
                unit_price = item_price.price
        elif line.unit_price is not None:
            unit_price = line.unit_price
        else:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No unit price found in Customer Item Price, Price List, or line input")

        if sq_line is not None and unit_price != sq_line.unit_price:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit Price differs from the Sales Quotation unit price")

        gross_amount = line.quantity * unit_price
        dsc_amount = Decimal("0.00")
        dsc_percentage = Decimal("0.00")

        if line.discount_percentage is not None:
            dsc_percentage = line.discount_percentage
            if dsc_percentage < Decimal("0") or dsc_percentage > Decimal("100"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage must be between 0 and 100")
        elif line.discount_amount is not None:
            dsc_amount = line.discount_amount
            if dsc_amount < Decimal("0") or dsc_amount > gross_amount:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount cannot be negative")
            dsc_percentage = (dsc_amount / gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")

        if line.discount_percentage is not None and line.discount_amount is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Cannot implement both discount percentage and discount amount at the same time")

        tax_rate = line.tax_rate if line.tax_rate is not None else new_order.tax_rate
        if tax_rate < Decimal("0") or tax_rate > Decimal("100"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax Rate must be between 0 and 100")

        delivery_date = line.delivery_date if line.delivery_date is not None else new_order.delivery_date
        if delivery_date.date() < new_order.order_date.date() or delivery_date.date() < current_date:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery date cannot be before order date")

        warehouse = None
        if line.warehouse_id is not None:
            warehouse = warehouseRepository.get_warehouse_by_id(db, line.warehouse_id)
            if warehouse is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
            if not warehouse.is_active:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")
            warehouse = line.warehouse_id

        stock_qty = line.quantity * line.conversion_factor
        net_amount = gross_amount - dsc_amount
        tax_amount = net_amount * (tax_rate/Decimal("100"))
        line_total = net_amount + tax_amount

        subtotal_amount += gross_amount
        total_discount_amount += dsc_amount
        total_tax_amount += tax_amount

        prepared_lines.append(
            {
                "sales_quotation_line_id": line.sales_quotation_line_id,
                "item_id": line.item_id,
                "description": line.description,
                "quantity": line.quantity,
                "uom_id": line.uom_id,
                "conversion_factor": line.conversion_factor,
                "stock_quantity": stock_qty,
                "unit_price": unit_price,
                "discount_percentage": dsc_percentage,
                "discount_amount": dsc_amount,
                "tax_rate": tax_rate,
                "tax_amount": tax_amount,
                "line_total": line_total,
                "warehouse_id": warehouse,
                "delivery_date": line.delivery_date,
                "delivered_qty": None,
                "invoiced_qty": None
            }
        )

    grand_total = subtotal_amount - total_discount_amount + total_tax_amount
    new_data = {
        "document_number": new_order.document_number,
        "customer_id": new_order.customer_id,
        "price_list_id": new_order.price_list_id,
        "sales_quotation_id": new_order.sales_quotation_id,
        "order_date": new_order.order_date,
        "delivery_date": new_order.delivery_date,
        "currency_id": new_order.currency_id,
        "payment_terms_id": new_order.payment_terms_id,
        "billing_address": new_order.billing_address,
        "shipping_address": new_order.shipping_address,
        "status": Status.DRAFT.value,
        "tax_rate": tax_rate,
        "subtotal_amount": subtotal_amount,
        "total_discount_amount": total_discount_amount,
        "total_tax_amount": total_tax_amount,
        "grand_total": grand_total,
        "remarks": new_order.remarks,
        "created_by": "System",
        "submitted_at": None
    }
    return repository.create_sales_order(db, new_data, prepared_lines)

def submit_sales_order(db: Session, order_id: int):
    order = repository.get_sales_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales Order ID is not found")

    if order.status != Status.DRAFT.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only draft documents can be submitted")

    if not order.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Sales Order must have at least one line")

    sales_quotation = None
    quotation_lines: dict[int, object] = {}

    if order.sales_quotation_id is not None:
        sales_quotation = sqRepository.get_sales_quotation_by_id(db, order.sales_quotation_id)
        if sales_quotation is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales Quotation is not found")
        if sales_quotation.status == sqStatus.REJECTED.value:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Sales Quotation is rejected")
        if sales_quotation.status not in (sqStatus.ACCEPTED.value, sqStatus.PARTIALLY_ORDERED.value):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Sales Quotation must be accepted or partially ordered")
        quotation_lines = {ql.id: ql for ql in sales_quotation.lines}

    ordered_by_ql_id: dict[int, Decimal] = {}

    for line in order.lines:
        if line.delivered_qty is None:
            line.delivered_qty = Decimal("0")
        if line.invoiced_qty is None:
            line.invoiced_qty = Decimal("0")

        if line.sales_quotation_line_id is not None:
            if sales_quotation is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Order Header does not have a linked Sales Quotation")
            sq_line = quotation_lines.get(line.sales_quotation_line_id)
            if sq_line is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Linked Sales Quotation Line ID is not found")
            ordered_by_ql_id[sq_line.id] = ordered_by_ql_id.get(sq_line.id, Decimal("0")) + line.quantity

    if sales_quotation is not None and ordered_by_ql_id:
        all_ordered = all(
            ordered_by_ql_id.get(ql.id, Decimal("0")) >= ql.quantity
            for ql in sales_quotation.lines
            )
        sales_quotation.status = sqStatus.ORDERED.value if all_ordered else sqStatus.PARTIALLY_ORDERED.value

    order.status = Status.SUBMITTED.value
    order.submitted_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(order)
    return order

def cancel_sales_order(db: Session, order_id: int):
    order = repository.get_sales_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not found")

    if order.status == Status.CANCELLED.value:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order is already cancelled")

    order.status = Status.CANCELLED.value

    if order.sales_quotation_id is not None:
        sales_quotation = sqRepository.get_sales_quotation_by_id(db, order.sales_quotation_id)
        if sales_quotation is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Quotation ID is not found")
        sales_quotation.status = sqStatus.CANCELLED.value

    db.commit()
    db.refresh(order)
    return order

def update_sales_order(db: Session, order_id: int, update_order: HeaderUpdate):
    order = repository.get_sales_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not found")

    update_data = update_order.model_dump(exclude_unset=True)
    has_lines = update_data.pop("lines", None)

    for key, value in update_data.items():
        setattr(order, key, value)

    if order.customer_id is not None:
        customer = customerRepository.get_customer_profile_by_id(db, order.customer_id)
        if customer is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")
    
    current_date = datetime.now(timezone.utc).date()
    if order.price_list_id is not None:
        price_list = plRepository.get_price_list_by_id(db, order.price_list_id)
        if price_list is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
        if not price_list.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List ID is inactive")

    if order.sales_quotation_id is not None:
        sales_quotation = sqRepository.get_sales_quotation_by_id(db, order.sales_quotation_id)
        if sales_quotation is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Quotation ID is not found")
        if sales_quotation.valid_until.date() < current_date:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation ID is expired")

    if order.delivery_date is not None and (order.delivery_date.date() < current_date or (order.order_date is not None and order.delivery_date.date() < order.order_date.date())):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Delivery date cannot be before order date or be in the past")

    if order.currency_id is not None:
        currency = currencyRepository.get_currency_by_id(db, order.currency_id)
        if currency is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Currency ID is not found")
        if not currency.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Currency ID is inactive")

    if order.payment_terms_id is not None:
        payment_terms = sptRepository.get_payment_term_by_id(db, order.payment_terms_id)
        if payment_terms is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Payment Terms is not found")
        if not payment_terms.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Payment Terms is inactive")

    if order.tax_rate is not None and (order.tax_rate < Decimal("0") or order.tax_rate > Decimal("100")):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax Rate must be between 0 and 100")

    prepared_lines: list[dict] | None = None

    if has_lines is not None:
        if not has_lines and not update_order.lines:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order must have at least one line")

        subtotal_amount = Decimal("0")
        total_discount_amount = Decimal("0")
        total_tax_amount = Decimal("0")
        prepared_lines = []

        for line in update_order.lines:
            if (
                line.item_id is None
                or line.quantity is None
                or line.uom_id is None
                or line.conversion_factor is None
            ):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Missing fields are required")
            
            if order.sales_quotation_id is not None and line.sales_quotation_line_id is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation ID cannot be implemented when Sales Quotation Line ID is missing")

            sq_line = None
            if line.sales_quotation_line_id is not None:
                sq_line = sqRepository.get_sales_quotation_by_line_id(db, line.sales_quotation_line_id)
                if sq_line is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Linked Sales Quotation ID is not found")
                if order.sales_quotation_id is not None and sq_line.quotation_id != order.sales_quotation_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Quotation Line does not belong to the selected Sales Quotation")
                if order.sales_quotation_id is None and line.sales_quotation_line_id is not None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Header does not have a linked sales quotation")
                if line.quantity > sq_line.quantity:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity is more than sales quotation quantity")
                if line.item_id != sq_line.item_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID differs from the sales quotation Item ID")
                if line.uom_id != sq_line.uom_id:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID differs from the sales quotation UOM ID")
                if line.conversion_factor != sq_line.conversion_factor:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion factor differs from the sales quotation Conversion factor")
                if line.unit_price != sq_line.unit_price:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Unit price differs from the sales quotation unit price")

            if line.item_id is not None:
                item = itemRepository.get_item_by_id(db, line.item_id)
                if item is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
                if not item.is_active:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

            if line.quantity is not None and line.quantity <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Quantity must be positive")

            if line.uom_id is not None:
                uom = uomRepository.get_uom_by_id(db, line.uom_id)
                if uom is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "UOM ID is not found")
                if not uom.is_active:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "UOM ID is inactive")

            if line.conversion_factor is not None and line.conversion_factor <= Decimal("0"):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Conversion factor must be positive")

            if line.unit_price is None:
                item_price = plRepository.resolve_item_price(db, item_id=line.item_id, price_list_id=order.price_list_id, uom_id=line.uom_id, quantity = line.quantity, as_of= order.order_date or datetime.now(timezone.utc))
                if item_price is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item Price ID is not found")
                unit_price = item_price.price
            else:
                unit_price = line.unit_price

                if line.discount_percentage is not None and line.discount_amount is not None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Cannot implement discount percentage and discount amount at the same time")

                if line.discount_percentage is not None and (line.discount_percentage < Decimal("0") or line.discount_percentage > Decimal("100")):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage must be between 0 and 100")

            gross_amount = Decimal(line.quantity) * unit_price
            dsc_amount = Decimal("0.00")
            dsc_percentage: Decimal | None = None

            if line.discount_percentage is not None:
                dsc_amount = gross_amount * (line.discount_percentage/Decimal("100"))
                dsc_percentage = line.discount_percentage
            elif line.discount_amount is not None:
                dsc_amount = line.discount_amount
                dsc_percentage = (dsc_amount/gross_amount) * Decimal("100") if gross_amount > Decimal("0") else Decimal("0.00")

            if line.tax_rate is not None:
                tax_rate = line.tax_rate if line.tax_rate else order.tax_rate
                if tax_rate < Decimal("0") or tax_rate > Decimal("100"):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Tax rate must be between 0 and 100")

            if line.delivery_date is not None:
                delivery_date = line.delivery_date if line.delivery_date is not None else order.delivery_date
                if delivery_date.date() < order.order_date.date() or delivery_date.date() < current_date:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Delivery date cannot be before order date or be in the past")

            warehouse = None
            if line.warehouse_id is not None:
                warehouse = warehouseRepository.get_warehouse_by_id(db, line.warehouse_id)
                if warehouse is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Warehouse ID is not found")
                if not warehouse.is_active:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Warehouse ID is inactive")

            stock_qty = line.quantity * line.conversion_factor
            net_amount = gross_amount - dsc_amount
            tax_amount = net_amount * (tax_rate/Decimal("100"))
            line_total = net_amount + tax_amount

            subtotal_amount += gross_amount
            total_discount_amount += dsc_amount
            total_tax_amount += tax_amount

            prepared_lines.append(
                {
                    "item_id": line.item_id,
                    "description": line.description,
                    "quantity": line.quantity,
                    "uom_id": line.uom_id,
                    "conversion_factor": line.conversion_factor,
                    "stock_quantity": stock_qty,
                    "unit_price": unit_price,
                    "discount_percentage": dsc_percentage,
                    "discount_amount": dsc_amount,
                    "tax_rate": tax_rate,
                    "tax_amount": tax_amount,
                    "line_total": line_total,
                    "warehouse_id": warehouse,
                    "delivery_date": line.delivery_date,
                    "delivered_qty": None,
                    "invoiced_qty": None
                }
            )

        order.subtotal_amount = subtotal_amount
        order.total_tax_amount = total_tax_amount
        order.total_discount_amount = total_discount_amount
        order.grand_total = subtotal_amount - total_tax_amount + total_tax_amount

    return repository.update_sales_order(db, order, prepared_lines)

def create_delivery_note_from_order(db: Session, order_id: int):
    order = repository.get_sales_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Order ID is not found")
    if not order.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order must have at least one line")
    if order.status not in (Status.SUBMITTED.value or Status.PARTIAL.value):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order must be submitted or partial")

    delivery_date = datetime.now(timezone.utc)

    for line in order.lines:
        lines: list[dnLineCreate] = [
            dnLineCreate(
                sales_order_line_id=line.id,
                item_id=line.item_id,
                warehouse_id=None,
                quantity = line.quantity,
                uom_id=line.uom_id,
                conversion_factor=line.conversion_factor,
                batch_id=None,
                serial_id=None
            )
        ]

        header_create = dnHeaderCreate(
            document_number=order.document_number,
            customer_id=order.customer_id,
            sales_order_id=order.id,
            delivery_date=delivery_date,
            shipping_address=order.shipping_address,
            status = dnStatus.DRAFT.value,
            delivery_status = "None",
            carrier_name= "None",
            tracking_number= "None",
            vehicle_number = "None",
            remarks = f"Converted from Sales Order",
            lines = lines
        )
        return dnService.create_delivery_note(db, header_create)

def create_sales_invoice_from_order(db: Session, order_id: int):
    order = repository.get_sales_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Sales Order ID is not found")
    if not order.lines:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order must have at least one line")
    if order.status not in (Status.SUBMITTED.value or Status.PARTIAL.value or Status.PARTIALLY_INVOICED.value):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Sales Order must be submitted, partially ordered, or partially invoiced")

    for line in order.lines:
        lines: list[siLineCreate] = [
            siLineCreate(
                sales_order_line_id=line.id,
                delivery_note_line_id=None,
                item_id=line.item_id,
                description=line.description,
                quantity=line.quantity,
                uom_id=line.uom_id,
                conversion_factor=line.conversion_factor,
                unit_price=line.unit_price,
                discount_amount=None,
                discount_percentage=None,
                tax_rate=line.tax_rate
            )
        ]

        header_create = siHeaderCreate(
            document_number=order.document_number,
            customer_id=order.customer_id,
            sales_order_id=order.id,
            delivery_note_id=None,
            invoice_date=datetime.now(timezone.utc),
            currency_id=order.currency_id,
            price_list_id=order.price_list_id,
            payment_terms_id=order.payment_terms_id,
            billing_address=order.billing_address,
            status=siStatus.DRAFT.value,
            tax_rate=order.tax_rate,
            paid_amount = 0,
            remarks = "Converted from Sales Order",
            lines = lines
        )
        return siService.create_sales_invoice(db, header_create)