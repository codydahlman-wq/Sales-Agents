import os
from datetime import datetime, timedelta
from hubspot import HubSpot
from hubspot.crm.deals import ApiException as DealsApiException


class HubSpotClient:
    """Pulls deal pipeline data, contact info, and recent activity from HubSpot."""

    DEAL_PROPERTIES = [
        "dealname", "dealstage", "amount", "closedate", "pipeline",
        "hubspot_owner_id", "createdate", "notes_last_updated",
        "hs_lastmodifieddate", "hs_next_step", "description",
        "hs_deal_stage_probability", "num_associated_contacts",
    ]

    def __init__(self):
        self.client = HubSpot(access_token=os.environ["HUBSPOT_ACCESS_TOKEN"])

    def get_open_deals(self, owner_id: str) -> list[dict]:
        """Fetch all open deals owned by the given HubSpot owner."""
        filter_groups = [{
            "filters": [
                {"propertyName": "hubspot_owner_id", "operator": "EQ", "value": owner_id},
                {"propertyName": "dealstage", "operator": "NEQ", "value": "closedwon"},
                {"propertyName": "dealstage", "operator": "NEQ", "value": "closedlost"},
            ]
        }]
        response = self.client.crm.deals.search_api.do_search({
            "filterGroups": filter_groups,
            "properties": self.DEAL_PROPERTIES,
            "limit": 100,
            "sorts": [{"propertyName": "amount", "direction": "DESCENDING"}],
        })
        return [self._format_deal(d) for d in response.results]

    def get_deals_created_this_week(self, owner_id: str) -> list[dict]:
        """Fetch deals created in the last 7 days for the given owner."""
        week_ago = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%dT00:00:00Z")
        filter_groups = [{
            "filters": [
                {"propertyName": "hubspot_owner_id", "operator": "EQ", "value": owner_id},
                {"propertyName": "createdate", "operator": "GTE", "value": week_ago},
            ]
        }]
        response = self.client.crm.deals.search_api.do_search({
            "filterGroups": filter_groups,
            "properties": self.DEAL_PROPERTIES,
            "limit": 100,
            "sorts": [{"propertyName": "createdate", "direction": "DESCENDING"}],
        })
        return [self._format_deal(d) for d in response.results]

    def get_deal_contacts(self, deal_id: str) -> list[dict]:
        """Get contacts associated with a deal."""
        try:
            associations = self.client.crm.deals.associations_api.get_all(
                deal_id=deal_id, to_object_type="contacts"
            )
        except DealsApiException:
            return []

        contacts = []
        for assoc in associations.results:
            try:
                contact = self.client.crm.contacts.basic_api.get_by_id(
                    contact_id=assoc.id,
                    properties=["firstname", "lastname", "email", "jobtitle", "company"],
                )
                contacts.append({
                    "name": f"{contact.properties.get('firstname', '')} {contact.properties.get('lastname', '')}".strip(),
                    "email": contact.properties.get("email", ""),
                    "title": contact.properties.get("jobtitle", ""),
                    "company": contact.properties.get("company", ""),
                })
            except Exception:
                continue
        return contacts

    def get_recent_notes(self, deal_id: str, days: int = 7) -> list[dict]:
        """Get notes/engagements on a deal from the past N days."""
        since = datetime.utcnow() - timedelta(days=days)
        try:
            engagements = self.client.crm.deals.associations_api.get_all(
                deal_id=deal_id, to_object_type="notes"
            )
        except Exception:
            return []

        notes = []
        for eng in engagements.results[:10]:
            try:
                note = self.client.crm.objects.notes.basic_api.get_by_id(
                    note_id=eng.id,
                    properties=["hs_note_body", "hs_timestamp", "hs_createdate"],
                )
                created = note.properties.get("hs_createdate", "")
                if created:
                    created_dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                    if created_dt.replace(tzinfo=None) >= since:
                        notes.append({
                            "body": note.properties.get("hs_note_body", ""),
                            "created": created,
                        })
            except Exception:
                continue
        return notes

    def get_pipeline_stages(self, pipeline_id: str = "default") -> dict[str, dict]:
        """Fetch pipeline stage metadata for mapping stage IDs to names."""
        response = self.client.crm.pipelines.pipelines_api.get_by_id(
            object_type="deals", pipeline_id=pipeline_id
        )
        return {
            stage.id: {
                "label": stage.label,
                "display_order": stage.display_order,
                "probability": getattr(stage.metadata, "probability", None),
            }
            for stage in response.stages
        }

    def _format_deal(self, deal) -> dict:
        props = deal.properties
        return {
            "id": deal.id,
            "name": props.get("dealname", "Unknown"),
            "stage": props.get("dealstage", ""),
            "amount": props.get("amount", "0"),
            "close_date": props.get("closedate", ""),
            "pipeline": props.get("pipeline", "default"),
            "created": props.get("createdate", ""),
            "next_step": props.get("hs_next_step", ""),
            "description": props.get("description", ""),
            "stage_probability": props.get("hs_deal_stage_probability", ""),
            "last_modified": props.get("hs_lastmodifieddate", ""),
        }
