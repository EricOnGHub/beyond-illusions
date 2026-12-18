"""Editorial Global South taxonomy, shared by the publisher, renderer and validator."""
REGIONS = ("Latin America", "Asia", "Africa")
REGION_SLUGS = {"Latin America": "latin-america", "Asia": "asia", "Africa": "africa"}

def classify(record):
    """Normalize explicit regional assignments without replacing topical categories.

    A multiregional article is listed once on the hub and once in each relevant
    regional section. Region tags are reused for archive discovery. Do not infer
    a Global South classification merely from a passing country mention.
    """
    tags = record.setdefault("tags", {})
    selected = record.get("globalSouthRegions")
    if selected is None:
        selected = [] if record.get("globalSouth") is False else [r for r in REGIONS if r in tags.get("regions", [])]
    if not isinstance(selected, list) or any(r not in REGIONS for r in selected):
        raise ValueError("globalSouthRegions must contain Latin America, Asia, and/or Africa")
    selected = [r for r in REGIONS if r in selected]
    included = record.get("globalSouth", bool(selected))
    if type(included) is not bool or (selected and not included):
        raise ValueError("Global South regional assignments require globalSouth=true")
    record["globalSouth"], record["globalSouthRegions"] = included, selected
    tags["regions"] = list(dict.fromkeys(tags.get("regions", []) + selected))
    topics = [t for t in tags.get("topics", []) if t != "Global South"]
    tags["topics"] = topics + (["Global South"] if included else [])
    return record
