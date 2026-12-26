from app.sales.pricing_rules import repository
from app.sales.customer_settings.customer_groups import repository as CGRepository
from app.systemadministration.customers import repository as customerRepository
from app.inventory.items import repository as itemRepository
from app.sales.price_lists import repository as plRepository
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.sales.pricing_rules.schemas import RuleCreate, RuleUpdate, Activation
from app.sales.pricing_rules.enums import RuleType
from decimal import Decimal
from datetime import datetime, timezone

def get_pricing_rules(db: Session):
    rules = repository.get_pricing_rules(db)
    if not rules:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No pricing rules were found")
    return rules

def get_pricing_rule_by_id(db: Session, rule_id: int):
    rule = repository.get_pricing_rule_by_id(db, rule_id)
    if rule is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Pricing Rule ID is not found")
    return rule

def get_activated_pricing_rules(db: Session):
    rules = repository.get_activated_pricing_rules(db)
    if not rules:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "No activated pricing rules were found")
    return rules

def get_pricing_rules_by_item_id(db: Session, item_id: int):
    rules = repository.get_pricing_rules_by_item_id(db, item_id)
    if not rules:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID does not have a Pricing Rule")
    return rules

def get_pricing_rules_by_customer_group_id(db: Session, group_id: int):
    rules = repository.get_pricing_rules_by_customer_group_id(db, group_id)
    if not rules:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer Group ID does not have a Pricing Rule")
    return rules

def get_pricing_rules_by_customer_id(db: Session, customer_id: int):
    rules = repository.get_pricing_rules_by_customer_id(db, customer_id)
    if not rules:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID does not have a Pricing Rule")
    return rules

def get_pricing_rules_by_price_list_id(db: Session, list_id: int):
    rules = repository.get_pricing_rules_by_price_list_id(db, list_id)
    if not rules:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Pricing List ID does not have a Pricing Rule")
    return rules

def create_pricing_rule(db: Session, new_rule: RuleCreate):
    existing_pricing_rule = repository.get_pricing_rule_by_name(db, new_rule.name)
    if existing_pricing_rule is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Pricing Rule already exists")

    min_qty: Decimal | None = new_rule.min_quantity
    if min_qty is not None and min_qty < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Minimnum quantity cannot be negative")

    max_qty: Decimal | None = new_rule.max_quantity
    if max_qty is not None:
        if max_qty < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Maximum quantity cannot be negative")
        if min_qty is not None and max_qty < min_qty:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Maximum quantity cannot be less than minimum quantity"
                                )
        
    if new_rule.customer_group_id is not None:
        group = CGRepository.get_customer_group_by_id(db, new_rule.customer_group_id)
        if group is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer Group ID is not found")
        if not group.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Customer Group ID is inactive")

    if new_rule.customer_id is not None:
        customer = customerRepository.get_customer_by_customer_id(db, new_rule.customer_id)
        if customer is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    if new_rule.item_id is not None:
        item = itemRepository.get_item_by_id(db, new_rule.item_id)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
        if not item.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

    if new_rule.price_list_id is not None:
        price_list = plRepository.get_price_list_by_id(db, new_rule.price_list_id)
        if price_list is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
        if not price_list.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List ID is inactive")

    current_date = datetime.now(timezone.utc).date()
    if new_rule.valid_until.date() < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Valid Until date cannot be in the past")
    if new_rule.valid_until.date() < new_rule.valid_from.date():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Valid Until date cannot be before valid from date")

    if new_rule.priority < 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Priority cannot be negative")

    rule_type = new_rule.rule_type.value if isinstance(new_rule.rule_type, RuleType) else new_rule.rule_type

    dsc_percentage: Decimal | None = None
    dsc_amount : Decimal | None = None
    fxd_price: Decimal | None = None

    if rule_type == RuleType.NONE.value:
        if any(v is not None for v in (new_rule.discount_percentage, new_rule.discount_amount, new_rule.fixed_price)):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Rule type None cannot specify discount or fixed price")
    elif rule_type == RuleType.PERCENTAGE_DISCOUNT.value:
        if new_rule.discount_percentage is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Invalid Rule type, change to Percentage Discount")
        if new_rule.discount_percentage < Decimal("0") or new_rule.discount_percentage > Decimal("100"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage must be between 0 and 100")
        if new_rule.discount_amount is not None or new_rule.fixed_price is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount and fixed price are not allowed for rule type percentage discount")
        dsc_percentage = new_rule.discount_percentage
    elif rule_type == RuleType.FIXED_AMOUNT_DISCOUNT.value:
        if new_rule.discount_amount is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount is required for fixed amount discount rule type")
        if new_rule.discount_amount < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount cannot be negative")
        if new_rule.discount_percentage is not None or new_rule.fixed_price is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage and fixed price are not allowed for rule type percentage amount")
        dsc_amount = new_rule.discount_amount
    elif rule_type == RuleType.FIXED_PRICE.value:
        if new_rule.fixed_price is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Fixed price is required for fixed price rule")
        if new_rule.fixed_price < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Fixed price cannot be negative")
        if new_rule.discount_percentage is not None or new_rule.discount_amount is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage and discount amount are not allowede for rule type fixed price")
        fxd_price = new_rule.fixed_price
    elif rule_type == RuleType.MARKUP_PERCENTAGE.value:
        if new_rule.discount_percentage is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Markup percentage is required for rule type markup percentage")
        if new_rule.discount_percentage < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Markup percentage cannto be negative")
        if new_rule.discount_amount is not None and new_rule.fixed_price is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount and fixed price are not allowed for markup percentage rule type")
        dsc_percentage = new_rule.discount_percentage
    elif rule_type == RuleType.MARKUP_AMOUNT.value:
        if new_rule.discount_amount is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Markup amount is required for type markup amount")
        if new_rule.discount_amount < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Markup amount cannot be negative")
        if new_rule.discount_percentage is not None and new_rule.fixed_price is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Markup Percentage and fixed price are not allowed for markup percentage and fixed price rule")
        dsc_amount = new_rule.discount_amount
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Invalid Rule Type")
    new_data = {
        "name": new_rule.name,
        "rule_type": rule_type,
        "discount_percentage": dsc_percentage,
        "discount_amount": dsc_amount,
        "fixed_price": fxd_price,
        "min_quantity": min_qty,
        "max_quantity": max_qty,
        "customer_group_id": new_rule.customer_group_id,
        "customer_id": new_rule.customer_id,
        "item_id": new_rule.item_id,
        "price_list_id": new_rule.price_list_id,
        "valid_from": new_rule.valid_from,
        "valid_until": new_rule.valid_until,
        "priority": new_rule.priority,
        "is_active": True
    }
    return repository.create_pricing_rule(db, new_data)

def update_pricing_rule(db: Session, rule_id: int, update_rule: RuleUpdate):
    rule = repository.get_pricing_rule_by_id(db, rule_id)
    if rule is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Pricing Rule ID is not found")
    if not rule.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Pricing Rule ID is inactive")

    update_data = update_rule.model_dump(exclude_unset=True)
    rule_type_changed = "rule_type" in update_data
    for key, value in update_data.items():
        setattr(rule, key, value)

    min_qty: Decimal | None = rule.min_quantity if rule.min_quantity is not None else None
    if min_qty is not None and min_qty < Decimal("0"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Minimum quantity cannot be negative")

    max_qty: Decimal | None = rule.max_quantity if rule.max_quantity is not None else None
    if max_qty is not None:
        if max_qty < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Maximum quantity cannot be negative")
        if min_qty is not None and max_qty < min_qty:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Maximum quantity cannot be less than minimum quantity")

    if rule.customer_group_id is not None:
        group = CGRepository.get_customer_group_by_id(db, rule.customer_group_id)
        if group is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer Group ID is not found")
        if not group.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Customer Group ID is inactive")

    if rule.customer_id is not None:
        customer = customerRepository.get_customer_by_customer_id(db, rule.customer_id)
        if customer is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Customer ID is not found")

    if rule.item_id is not None:
        item = itemRepository.get_item_by_id(db, rule.item_id)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Item ID is not found")
        if not item.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Item ID is inactive")

    if rule.price_list_id is not None:
        price_list = plRepository.get_price_list_by_id(db, rule.price_list_id)
        if price_list is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Price List ID is not found")
        if not price_list.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Price List ID is inactive")

    current_date = datetime.now(timezone.utc).date()
    valid_from = rule.valid_from.date() if isinstance(rule.valid_from, datetime) else rule.valid_from
    valid_until = rule.valid_until.date() if isinstance(rule.valid_until, datetime) else rule.valid_until

    if valid_until is not None and valid_until < current_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Valid Until date cannot be in the past")
    if valid_from is not None and valid_until is not None and valid_until < valid_from:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Valid until date cannot be before valid from date")

    if rule.priority is not None and rule.priority < 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail ="Priority cannot be negative")

    rule_type = rule.rule_type.value if isinstance(rule.rule_type, RuleType) else rule.rule_type

    dsc_percentage = rule.discount_percentage if rule.discount_percentage is not None else None
    dsc_amount = rule.discount_amount if rule.discount_amount is not None else None
    fxd_price = rule.fixed_price if rule.fixed_price is not None else None

    if rule_type == RuleType.NONE.value:
        if rule_type_changed and any(v is not None for v in (dsc_percentage, dsc_amount, fxd_price)):
            dsc_amount = dsc_percentage = fxd_price = None
        if any(v is not None for v in (dsc_percentage, dsc_amount, fxd_price)):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Rule type non cannot specify discount or fixed price")
    elif rule_type == RuleType.PERCENTAGE_DISCOUNT.value:
        if rule_type_changed:
            dsc_amount = fxd_price = None
        if dsc_percentage is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage is required for percentage discount rule type")
        if dsc_percentage < Decimal("0") or dsc_percentage > Decimal("100.00"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage must be between 0 and 100")
        if dsc_amount is not None and fxd_price is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount and fixed price are not allowed for percentage discount rule type")
    elif rule_type == RuleType.FIXED_AMOUNT_DISCOUNT.value:
        if rule_type_changed:
            dsc_percentage = fxd_price = None
        if dsc_amount is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount is required for fixed amount discount rule type")
        if dsc_amount < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount cannot be negative")
        if dsc_percentage is not None and fxd_price is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount percentage and fixed price are not allowed for percentage amount rule type")
    elif rule_type == RuleType.FIXED_PRICE.value:
        if rule_type_changed:
            dsc_percentage = dsc_amount = None
        if fxd_price is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Fixed price is required for fixed price rule type")
        if fxd_price < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Fixed price cannot be negative")
        if dsc_amount is not None and dsc_percentage is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Discount amount and discount percentage are not allowed for fixed price rule type")
    elif rule_type == RuleType.MARKUP_PERCENTAGE.value:
        if rule_type_changed:
            dsc_amount = fxd_price = None
        if dsc_percentage is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Markup percentage is required for markup percentage rule type")
        if dsc_percentage < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Markup percentage cannot be negative")
        if dsc_amount is not None and fxd_price is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Markup amount and fixed price are not allowed for markup percentage rule type")
    elif rule_type == RuleType.MARKUP_AMOUNT.value:
        if rule_type_changed:
            dsc_percentage = fxd_price = None
        if dsc_amount is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Markup amount is required for markup amount rule type")
        if dsc_amount < Decimal("0"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Markup amount cannot be negative")
        if dsc_percentage is not None and fxd_price is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Markup Percentage and Fixed price are not allowed for markup amount rule type")
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail = "Invalid rule type")

    rule.rule_type = rule_type
    rule.discount_amount = dsc_amount
    rule.discount_percentage = dsc_percentage
    rule.fixed_price = fxd_price

    return repository.update_pricing_rule(db, rule)

def activate_pricing_rule(db: Session, rule_id: int, activate: Activation):
    rule = repository.get_pricing_rule_by_id(db, rule_id)
    if rule is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Pricing Rule ID is not found")

    if activate.is_active is not None:
        rule.is_active = activate.is_active

    return repository.activate_pricing_rule(db, rule)