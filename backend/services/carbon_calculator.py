"""
Illustrative starter factors, expressed as kg CO2e per unit.
They are placeholders for learning and must be replaced with sourced,
region-appropriate factors before formal or scientific use.
"""
FACTORS={
("transport","car","km"):0.21,("transport","bus","km"):0.10,
("transport","train","km"):0.04,("transport","motorbike","km"):0.09,
("transport","bicycle","km"):0.0,("transport","walk","km"):0.0,
("food","meal","meal"):1.5,("food","beef","kg"):27.0,
("food","chicken","kg"):6.9,("food","vegetables","kg"):2.0,
("food","plant_based_meal","meal"):0.7,
("energy","electricity","kwh"):0.70,
}
def calculate_emissions(category,activity,quantity,unit):
    key=(category.lower(),activity.lower(),unit.lower())
    if key not in FACTORS:raise ValueError("Unsupported activity")
    return float(quantity)*FACTORS[key]
