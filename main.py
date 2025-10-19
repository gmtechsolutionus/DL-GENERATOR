"""
Mock Driver's License Generator
Generates realistic mock US driver's licenses using Faker and Pillow
"""

import io
import random
import string
from datetime import datetime, timedelta
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from faker import Faker

fake = Faker('en_US')

# State configurations
STATE_CONFIGS = {
    'CA': {
        'name': 'CALIFORNIA',
        'color': (0, 84, 164),  # California blue
        'header_height': 80,
        'dl_format': lambda: f"{random.choice(string.ascii_uppercase)}{random.randint(1000000, 9999999)}"
    },
    'NY': {
        'name': 'NEW YORK',
        'color': (0, 71, 160),  # NY blue
        'header_height': 75,
        'dl_format': lambda: f"{random.randint(100000000, 999999999)}"
    },
    'TX': {
        'name': 'TEXAS',
        'color': (0, 48, 135),  # Texas blue
        'header_height': 70,
        'dl_format': lambda: f"{random.randint(10000000, 99999999)}"
    },
    'FL': {
        'name': 'FLORIDA',
        'color': (0, 102, 204),  # Florida blue
        'header_height': 75,
        'dl_format': lambda: f"{random.choice(string.ascii_uppercase)}{random.randint(100, 999)}-{random.randint(100, 999)}-{random.randint(10, 99)}-{random.randint(100, 999)}-{random.randint(0, 9)}"
    }
}


def generate_dl_number(state='CA'):
    """Generate state-specific driver's license number"""
    return STATE_CONFIGS.get(state, STATE_CONFIGS['CA'])['dl_format']()


def generate_dates():
    """Generate issue and expiration dates"""
    issue_date = datetime.now() - timedelta(days=random.randint(0, 730))
    exp_date = issue_date + timedelta(days=1825)  # 5 years
    return issue_date, exp_date


def create_security_pattern(draw, width, height):
    """Create security pattern overlay"""
    # Faint grid pattern
    for x in range(0, width, 20):
        draw.line([(x, 0), (x, height)], fill=(230, 230, 230, 50), width=1)
    for y in range(0, height, 20):
        draw.line([(0, y), (width, y)], fill=(230, 230, 230, 50), width=1)


def generate_barcode_placeholder(width=400, height=100):
    """Generate a simple barcode-like placeholder"""
    barcode = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(barcode)
    
    # Draw vertical bars
    x = 10
    for _ in range(50):
        bar_width = random.choice([2, 3, 4, 5])
        draw.rectangle([x, 10, x + bar_width, height - 10], fill='black')
        x += bar_width + random.choice([2, 3, 4])
    
    return barcode


def generate_dl_image(data=None, photo=None):
    """
    Generate mock driver's license image
    
    Args:
        data (dict): User input data containing:
            - full_name: Full name (optional, uses Faker if not provided)
            - dob: Date of birth (optional)
            - address: Address (optional)
            - dl_number: DL number (optional)
            - issue_date: Issue date (optional)
            - exp_date: Expiration date (optional)
            - signature: Signature text (optional)
            - state: State code (default: CA)
            - watermark: Include watermark (default: True)
        photo: PIL Image object for photo (optional)
    
    Returns:
        PIL Image object
    """
    if data is None:
        data = {}
    
    # Extract or generate data
    state = data.get('state', 'CA').upper()
    state_config = STATE_CONFIGS.get(state, STATE_CONFIGS['CA'])
    
    full_name = data.get('full_name', fake.name()).upper()
    
    # Parse or generate DOB
    dob_str = data.get('dob')
    if dob_str:
        try:
            dob = datetime.strptime(dob_str, '%Y-%m-%d')
        except:
            dob = fake.date_of_birth(minimum_age=18, maximum_age=80)
    else:
        dob = fake.date_of_birth(minimum_age=18, maximum_age=80)
    
    address = data.get('address', fake.address().replace('\n', ', '))
    dl_number = data.get('dl_number', generate_dl_number(state))
    
    # Parse or generate dates
    issue_str = data.get('issue_date')
    exp_str = data.get('exp_date')
    if issue_str and exp_str:
        try:
            issue_date = datetime.strptime(issue_str, '%Y-%m-%d')
            exp_date = datetime.strptime(exp_str, '%Y-%m-%d')
        except:
            issue_date, exp_date = generate_dates()
    else:
        issue_date, exp_date = generate_dates()
    
    signature = data.get('signature', full_name.split()[0] if full_name else 'Signature')
    watermark = data.get('watermark', True)
    
    # Image dimensions (credit card size at 300 DPI)
    width, height = 1013, 638
    
    # Create base image
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Try to load fonts, fallback to default
    try:
        font_title = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 36)
        font_header = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
        font_label = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
        font_value = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
        font_small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
        font_sig = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf', 32)
    except:
        font_title = ImageFont.load_default()
        font_header = ImageFont.load_default()
        font_label = ImageFont.load_default()
        font_value = ImageFont.load_default()
        font_small = ImageFont.load_default()
        font_sig = ImageFont.load_default()
    
    # Add security pattern
    create_security_pattern(draw, width, height)
    
    # Draw border
    draw.rectangle([10, 10, width-10, height-10], outline='gray', width=3)
    
    # Draw state header
    header_height = state_config['header_height']
    draw.rectangle([10, 10, width-10, 10 + header_height], fill=state_config['color'])
    draw.text((30, 25), state_config['name'], fill='white', font=font_title)
    draw.text((30, 60), "DRIVER LICENSE", fill='white', font=font_label)
    
    # Photo placeholder
    photo_x, photo_y = 30, 120
    photo_width, photo_height = 200, 250
    
    if photo:
        # Resize and paste provided photo
        photo_resized = photo.resize((photo_width, photo_height), Image.Resampling.LANCZOS)
        img.paste(photo_resized, (photo_x, photo_y))
    else:
        # Draw photo placeholder
        draw.rectangle([photo_x, photo_y, photo_x + photo_width, photo_y + photo_height], 
                      fill='lightgray', outline='darkgray', width=2)
        draw.text((photo_x + 60, photo_y + 110), "PHOTO", fill='gray', font=font_header)
    
    # Information fields
    info_x = photo_x + photo_width + 30
    info_y = 120
    line_height = 50
    
    fields = [
        ('DL', dl_number),
        ('NAME', full_name),
        ('DOB', dob.strftime('%m/%d/%Y')),
        ('ISS', issue_date.strftime('%m/%d/%Y')),
        ('EXP', exp_date.strftime('%m/%d/%Y')),
    ]
    
    for label, value in fields:
        draw.text((info_x, info_y), label, fill='gray', font=font_label)
        draw.text((info_x, info_y + 20), value, fill='black', font=font_value)
        info_y += line_height
    
    # Address field
    addr_y = 380
    draw.text((30, addr_y), 'ADDRESS', fill='gray', font=font_label)
    
    # Wrap address text
    max_width = width - 60
    words = address.split()
    lines = []
    current_line = []
    
    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font_small)
        if bbox[2] - bbox[0] < max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))
    
    # Draw address lines
    for i, line in enumerate(lines[:2]):  # Max 2 lines
        draw.text((30, addr_y + 25 + i * 25), line, fill='black', font=font_small)
    
    # Signature
    sig_y = 480
    draw.text((30, sig_y), 'SIGNATURE', fill='gray', font=font_label)
    draw.line([30, sig_y + 50, 400, sig_y + 50], fill='black', width=1)
    draw.text((35, sig_y + 20), signature, fill='blue', font=font_sig)
    
    # Barcode placeholder
    barcode = generate_barcode_placeholder(350, 80)
    img.paste(barcode, (550, 480))
    
    # Watermark
    if watermark:
        watermark_text = "MOCK ONLY - NOT VALID"
        draw.text((width//2 - 150, height - 40), watermark_text, 
                 fill=(255, 0, 0, 150), font=font_value)
    
    return img


def save_image(img, filename='mock_dl.png'):
    """Save image to file"""
    img.save(filename, 'PNG', dpi=(300, 300))
    return filename


def image_to_bytes(img, format='PNG'):
    """Convert PIL Image to bytes"""
    img_io = io.BytesIO()
    img.save(img_io, format, dpi=(300, 300))
    img_io.seek(0)
    return img_io


if __name__ == '__main__':
    # Test generation
    test_data = {
        'full_name': 'John Doe',
        'dob': '1990-05-15',
        'address': '123 Main Street, Los Angeles, CA 90001',
        'state': 'CA',
        'watermark': True
    }
    
    img = generate_dl_image(test_data)
    save_image(img, 'test_mock_dl.png')
    print("Test image generated: test_mock_dl.png")
