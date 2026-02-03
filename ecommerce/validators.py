from django.core.exceptions import ValidationError
from django.core.validators import BaseValidator
import re

class MinimumLengthValidator(BaseValidator):
    message = 'Ensure this value has at least %(limit_value)d character(s) (it has %(show_value)d).'
    code = 'min_length'

    def compare(self, value, limit):
        return len(value) < limit

    def clean(self, value):
        return len(value)

class PhoneNumberValidator:
    message = 'Enter a valid phone number.'
    code = 'invalid_phone'

    def __init__(self, message=None, code=None):
        if message:
            self.message = message
        if code:
            self.code = code

    def __call__(self, value):
        cleaned = re.sub('[\\s\\-\\(\\)\\.]', '', value)
        if not re.match('^\\+?\\d{10,15}$', cleaned):
            raise ValidationError(self.message, code=self.code)

class PositiveDecimalValidator:
    message = 'Ensure this value is greater than or equal to %(min_value)s.'
    code = 'min_value'

    def __init__(self, min_value=0):
        self.min_value = min_value

    def __call__(self, value):
        if value < self.min_value:
            raise ValidationError(self.message, code=self.code, params={'min_value': self.min_value})

class SlugValidator:
    message = 'Enter a valid slug (lowercase letters, numbers, hyphens only).'
    code = 'invalid_slug'

    def __call__(self, value):
        if not re.match('^[a-z0-9]+(?:-[a-z0-9]+)*$', value):
            raise ValidationError(self.message, code=self.code)

class ImageSizeValidator:

    def __init__(self, max_size_mb=5):
        self.max_size = max_size_mb * 1024 * 1024
        self.max_size_mb = max_size_mb

    def __call__(self, value):
        if value.size > self.max_size:
            raise ValidationError(f'Image file size must be less than {self.max_size_mb}MB. Current size: {value.size / (1024 * 1024):.2f}MB')

class PasswordStrengthValidator:

    def __init__(self, min_length=8, require_uppercase=True, require_lowercase=True, require_digit=True):
        self.min_length = min_length
        self.require_uppercase = require_uppercase
        self.require_lowercase = require_lowercase
        self.require_digit = require_digit

    def __call__(self, value):
        errors = []
        if len(value) < self.min_length:
            errors.append(f'Password must be at least {self.min_length} characters long.')
        if self.require_uppercase and (not any((c.isupper() for c in value))):
            errors.append('Password must contain at least one uppercase letter.')
        if self.require_lowercase and (not any((c.islower() for c in value))):
            errors.append('Password must contain at least one lowercase letter.')
        if self.require_digit and (not any((c.isdigit() for c in value))):
            errors.append('Password must contain at least one digit.')
        if errors:
            raise ValidationError(errors)

def validate_rating(value):
    if value < 1 or value > 5:
        raise ValidationError('Rating must be between 1 and 5.', code='invalid_rating')

def validate_quantity(value):
    if value < 1:
        raise ValidationError('Quantity must be at least 1.', code='invalid_quantity')

def validate_price(value):
    if value < 0:
        raise ValidationError('Price cannot be negative.', code='invalid_price')