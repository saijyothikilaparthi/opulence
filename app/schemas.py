from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import date
from enum import Enum


class EnquiryType(str, Enum):
    INDIVIDUAL = "individual"
    CORPORATE = "corporate"
    CUSTOMIZED = "customized"


class EnquiryCreate(BaseModel):
    enquiry_type: EnquiryType
    name: str = Field(..., min_length=1, max_length=100)
    phone: str = Field(..., min_length=7, max_length=20)
    email: Optional[str] = Field(None, max_length=100)
    company_name: Optional[str] = Field(None, max_length=150, validate_default=True)
    place: Optional[str] = Field(None, max_length=150)
    occasion: Optional[str] = Field(None, max_length=100)
    quantity: Optional[int] = Field(None, ge=1)
    budget: Optional[float] = Field(None, ge=0)
    required_date: Optional[date] = None
    theme: Optional[str] = Field(None, max_length=100)
    customization_details: Optional[str] = None
    personalize_hamper: Optional[str] = None
    file_url: Optional[str] = None

    @field_validator("company_name")
    def validate_corporate_fields(cls, v, info):
        enquiry_type = info.data.get("enquiry_type")
        if enquiry_type == EnquiryType.CORPORATE and not v:
            return "N/A"
        return v

    @field_validator("quantity")
    def validate_quantity(cls, v, info):
        enquiry_type = info.data.get("enquiry_type")
        if v is None:
            return v
        if enquiry_type == EnquiryType.CORPORATE and v < 50:
            raise ValueError("Corporate quantity must be 50 or above")
        if enquiry_type == EnquiryType.CUSTOMIZED and v < 20:
            raise ValueError("Celebrations quantity must be 20 or above")
        return v


class OrderCreate(BaseModel):
    source: Optional[str] = Field("offline", max_length=50)  # whatsapp, instagram, offline
    enquiry_id: Optional[int] = None
    category_type: Optional[str] = None
    customer_name: str = Field(..., min_length=1, max_length=100)
    phone: str = Field(..., min_length=7, max_length=20)
    email: Optional[str] = Field(None, max_length=100)
    company_name: Optional[str] = Field(None, max_length=150)
    event: Optional[str] = Field(None, max_length=100)
    occasion: Optional[str] = Field(None, max_length=100)
    quantity: Optional[int] = Field(1, ge=1)
    amount: Optional[float] = Field(None, ge=0)
    amount_paid: Optional[float] = Field(0, ge=0)
    status: Optional[str] = Field("pending", max_length=30)
    payment_status: Optional[str] = Field("unpaid", max_length=30)  # unpaid, partial, paid
    details: Optional[str] = None
    notes: Optional[str] = None
