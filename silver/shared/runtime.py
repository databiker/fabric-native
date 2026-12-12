"""Shared checks and upsert statement for the two sample adapters."""
import re
from uuid import UUID

# Execution order is shared. Customer must be available for the orphan check.
ENTITIES = ('customer', 'subscription')


def sources(entries):
    names = []
    for entry in entries:
        name = entry["name"]
        if not re.fullmatch("[a-z][a-z0-9_]*", name) or name in names:
            raise ValueError("Unsafe or duplicate shortcut name")
        if entry["path"] != "Tables" or (set(entry["target"]) - {"type"} != {"oneLake"}
                or str(entry["target"].get("type", "OneLake")).lower() != "onelake"):
            raise ValueError("Expected a OneLake table")
        target = entry["target"]["oneLake"]
        for key in ("workspaceId", "itemId"):
            if not UUID(target[key]).int:
                raise ValueError("Expected a specific external ID")
        if target["path"] != "Tables/" + name:
            raise ValueError("Review source path for " + name)
        names.append(name)
    if not {"customers", "subscriptions"}.issubset(names):
        raise ValueError("Required Bronze shortcut removed")
    return names


def checks(entity):
    yield "keys", f"""SELECT record_id FROM candidate_{entity}
        GROUP BY record_id HAVING record_id IS NULL OR trim(record_id) = ''
        OR count(*) > 1"""
    if entity == "customer":
        yield "name", """SELECT * FROM candidate_customer
            WHERE customer_name IS NULL OR customer_name = ''"""
        yield "ambiguous event", """SELECT trim(cust_id) FROM bronze_customers
            GROUP BY trim(cust_id), updated_at, event_id HAVING count(*) > 1"""
    if entity == "subscription":
        yield "orphan", """SELECT s.record_id FROM candidate_subscription s
            LEFT JOIN candidate_customer c ON s.customer_id = c.record_id
            WHERE c.record_id IS NULL"""
        yield "plan", """SELECT * FROM candidate_subscription
            WHERE plan IS NULL OR plan = ''"""


def verify(entity, count):
    if not re.fullmatch("[a-z][a-z0-9_]*", entity):
        raise ValueError("Invalid entity")
    rows = count("SELECT * FROM candidate_" + entity)
    if not rows:
        raise ValueError(entity + ": empty candidate")
    for label, sql in checks(entity):
        if count(sql):
            raise ValueError(entity + ": " + label)
    return rows


def merge_sql(entity):
    return f"""MERGE INTO silver_{entity} AS t USING candidate_{entity} AS s
    ON t.record_id = s.record_id
    WHEN MATCHED THEN UPDATE SET *
    WHEN NOT MATCHED THEN INSERT *"""
