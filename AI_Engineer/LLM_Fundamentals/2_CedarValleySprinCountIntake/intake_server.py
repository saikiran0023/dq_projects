"""Cedar Valley Intake - MCP server (STARTER).

This is the reusable tool layer: it holds
the data and state, and exposes tools for the agent to call.

PROVIDED FOR YOU (below, already written - read it, but you don't need to change it):
  - imports and the count-window constants
  - the taxonomy lookup layer: normalize(), load_taxonomy(), and resolve()

YOU WILL ADD, as you work through the project:
  - Step 2: the Observation model
  - Step 3: the Roster class
  - Step 4: the validate() helper
  - Steps 5-7: the FastMCP server and its four tools

Run everything from the project folder so the "data/..." paths resolve.
"""
import json
import re

from pydantic import BaseModel, Field, ValidationError
from fastmcp import FastMCP

COUNT_WINDOW_START = "2026-05-01"   # the count runs through May 2026
COUNT_WINDOW_END = "2026-05-31"
SITES = ["Cedar Ridge", "Marsh", "North Marsh"]


# ==========================================================================
# PROVIDED: the taxonomy lookup layer.
# This is typical Python code - loading JSON and
# building a dictionary. Read it so you know what resolve() returns, then
# move on. You will not change anything in this section.
# ==========================================================================
def normalize(text):
    return text.strip().lower()


def load_taxonomy():
    """Build one lookup: every canonical name, scientific name, and alias -> its record."""
    with open("data/taxonomy_subset.json") as f:
        species = json.load(f)["species"]

    by_code = {}
    lookup = {}
    for s in species:
        by_code[s["speciesCode"]] = s
        lookup[normalize(s["comName"])] = s
        lookup[normalize(s["sciName"])] = s
        if s["category"] != "species":            # index the group stem: "gull sp." -> "gull"
            lookup[normalize(s["comName"].replace(" sp.", ""))] = s

    with open("data/aliases.json") as f:
        aliases = json.load(f)["aliases"]
    for alias in aliases:
        lookup[normalize(alias)] = by_code[aliases[alias]]

    return by_code, lookup


BY_CODE, LOOKUP = load_taxonomy()


def resolve(text):
    """Return the matching taxon record, or None. Exact dict lookup only (no fuzzy matching):
    the caller passes the species name; we match it against canonical names, scientific names,
    and the alias table. Pulling the species out of surrounding words is the agent's job."""
    query = normalize(text)
    if query in LOOKUP:
        return LOOKUP[query]
    return None


# ==========================================================================
# STEP 2 - YOUR CODE: the Observation model
# A Pydantic model that describes one clean record and validates its shape.
# ==========================================================================
class Observation(BaseModel):
    species_code: str
    common_name: str
    scientific_name: str
    count: int = Field(gt=0)
    date: str
    location: str = Field(min_length=1)
    source: str


# ==========================================================================
# STEP 3 - YOUR CODE: the Roster class
# The accumulating run state: the clean roster and the review queue.
# ==========================================================================
class Roster:
    def __init__(self):
        self.clean = []
        self.review = []
    
    def duplicate_of(self, record):
        for clean_record in self.clean:
            is_species_code_equal = clean_record["species_code"] == record["species_code"]
            is_date_equal = clean_record["date"] == record["date"]
            is_location_equal = clean_record["location"].strip().lower() == record["location"].strip().lower()
            if is_species_code_equal and is_date_equal and is_location_equal:
                return clean_record["record_id"]
        return None

    def add(self, record):
        record_copy = record.copy()
        record_id = f"obs-{len(self.clean)+1}"
        record_copy["record_id"] = record_id
        self.clean.append(record_copy)
        return record_id
    
    def flag(self, raw_input, source, reason, existing_record_id=None):
        review_record = {
            "raw_input": raw_input,
            "source": source,
            "reason": reason,
            "existing_record_id": existing_record_id,
        }
        if review_record not in self.review:
            self.review.append(review_record)

# ==========================================================================
# STEP 4 - YOUR CODE: the validate() helper
# Returns {"valid": bool, "errors": [...]} for a candidate record.
# ==========================================================================
def validate(record):
    errors = []

    try:
        Observation(**record)
    except ValidationError as e:
        errors.append(str(e))
    
    date = record.get("date", "")
    match = re.search(r"^\d{4}-\d{2}-\d{2}$", date)
    if not match:
        errors.append("The date format is not in the expected ISO format: YYYY-MM-DD")
    elif not COUNT_WINDOW_START <= date <= COUNT_WINDOW_END:
        errors.append("The date is outside the count window of May 2026")

    species_code = record.get("species_code")
    code_record = BY_CODE.get(species_code)
    if code_record is not None and code_record["category"] != "species":
        errors.append("This record corresponds to a group, not a single species.") 

    return {"valid": len(errors) == 0, "errors": errors}


# ==========================================================================
# STEPS 5-7 - YOUR CODE: the FastMCP server and its four tools
# Create the server and the module-scope ROSTER, then add:
#   resolve_species, validate_observation, commit_observation, flag_for_review
# ==========================================================================
mcp = FastMCP("Cedar Valley Intake")
ROSTER = Roster()

@mcp.tool()
def resolve_species(text: str):
    """Resolve a messy species name, nickname, or typo to a canonical eBird taxon. Do NOT
    guess the species yourself. If the returned category is not "species" (e.g. a "spuh"
    group like "gull sp.") or match is "no_match", flag the record instead of committing.

    Args:
        text: the singular species name from the note, with surrounding words removed.
            Drop counts and filler and make it singular: 'pair of mallards' -> 'mallard',
            'half a dozen cedar waxwings' -> 'cedar waxwing', 'some kind of gull' -> 'gull',
            'a couple hawks' -> 'hawk'. Keep the observer's own spelling; do NOT fix typos
            ('Canda Goose' stays 'Canda Goose'). This tool only does an exact lookup.
    """
    record = resolve(text)
    if record is None:
        return {"match": "no_match"}
    return {
        "match": "ok",
        "species_code": record["speciesCode"],
        "common_name": record["comName"],
        "scientific_name": record["sciName"],
        "category": record["category"],
    }

@mcp.tool()
def validate_observation(record: dict):
    """Check a candidate record before committing: shape, a date in the count window, and a
    real 'species' code.

    Args:
        record: dict with species_code, common_name, scientific_name, count, date, location, source
    """
    return validate(record)

@mcp.tool()
def commit_observation(record: dict, raw_input: str=""):
    """Authoritative gate: re-validates AND checks for duplicates, so nothing bad gets in. A
    duplicate is not committed; this tool records it as 'possible_duplicate' itself, so you do
    not need to flag duplicates separately.

    Args:
        record: the observation dict
        raw_input: the original note verbatim (kept on the review item if it's a duplicate)
    """
    check = validate(record)
    if not check["valid"]:
        return {"committed": False, "errors": check["errors"]}

    duplicate_id = ROSTER.duplicate_of(record)
    if duplicate_id:
        ROSTER.flag(
            raw_input or record["common_name"],
            record["source"],
            "possible_duplicate",
            duplicate_id
        )
        return {"committed": False, "duplicate": True, "existing_record_id": duplicate_id}
    
    return {"committed": True, "record_id": ROSTER.add(record)}

@mcp.tool()
def flag_for_review(raw_input: str, source: str, reason: str):
    """Record a human-review item instead of guessing.

    Args:
        raw_input: the note verbatim
        source: which source it came from
        reason: ambiguous_species | ambiguous_count | missing_date | out_of_taxonomy | incomplete_record
    """
    ROSTER.flag(raw_input, source, reason)
    return {"queued": True}
