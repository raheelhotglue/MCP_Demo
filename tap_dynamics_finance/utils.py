import re

def to_snake_case(name: str) -> str:
    """
    Convert PascalCase / camelCase strings to snake_case.
    
    Example:
        EcoResCategoryBiEntity -> eco_res_category_bi_entity
    """
    # insert underscore before capital letters (not at start), then lower
    s1 = re.sub(r'(.)([A-Z][a-z]+)', r'\1_\2', name)
    s2 = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', s1)
    return s2.lower()