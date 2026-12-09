"""The triage label filter is matched in SQL before paging, on REST, MCP and saved views."""
from datetime import timedelta

import httpx

from app import mcp_agent_tools
from app.main import app
from app.models.triage import TriageItem
from app.schemas.saved_view import SavedViewType
from app.services.saved_view_service import SavedViewService
from app.services.triage_service import TriageService
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (shared fixture)


async def _seed(factory, scenario) -> dict[str, int]:
    """Two labelled items older than 110 newer unlabelled ones, so the labelled items fall beyond the first page."""
    now = utc_now()
    complete = {"project_hint_id": scenario.projects[0], "priority_hint": 2}
    async with factory() as db:
        named = {
            "both": TriageItem(title="Holds both", labels=["defect", "frontend"], metadata_json={}, **complete,
                               created_at=now - timedelta(days=30)),
            "defect": TriageItem(title="Holds defect", labels=[" defect ", "defect"], metadata_json={}, **complete,
                                 created_at=now - timedelta(days=29)),
            "bare": TriageItem(title="Holds defect, no project", labels=["defect"], metadata_json={}, priority_hint=2,
                               created_at=now - timedelta(days=28)),
            "near": TriageItem(title="Near miss", labels=["defects", "Defect", " defect"], metadata_json={}, **complete,
                               created_at=now - timedelta(days=27)),
            "object": TriageItem(title="Not an array", labels={"defect": True}, metadata_json={}, **complete,
                                 created_at=now - timedelta(days=26)),
        }
        db.add_all(named.values())
        db.add_all(TriageItem(title=f"Newer {index}", labels=["other"], metadata_json={}, **complete,
                              created_at=now - timedelta(minutes=index)) for index in range(110))
        await db.commit()
        return {name: item.id for name, item in named.items()}


async def test_label_filter_reaches_items_beyond_the_first_page_on_rest_and_mcp(delivery_store):  # noqa: F811
    factory, scenario, _ = delivery_store
    ids = await _seed(factory, scenario)
    defect = {ids["both"], ids["defect"], ids["bare"]}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        # The default page of 100 holds none of them: a filter applied to the loaded page alone would find nothing.
        first_page = await client.get("/api/triage")
        assert first_page.status_code == 200, first_page.text
        assert len(first_page.json()) == 100
        assert not {item["id"] for item in first_page.json()} & defect

        listed = await client.get("/api/triage", params={"label": "defect"})
        assert listed.status_code == 200, listed.text
        assert {item["id"] for item in listed.json()} == defect

        paged = [(await client.get("/api/triage", params={"label": "defect", "limit": 1, "offset": offset})).json()
                 for offset in range(4)]
        assert [len(page) for page in paged] == [1, 1, 1, 0]
        assert {page[0]["id"] for page in paged[:3]} == defect

        both = await client.get("/api/triage", params=[("label", "defect"), ("label", "frontend")])
        assert [item["id"] for item in both.json()] == [ids["both"]]

        combined = await client.get("/api/triage", params={"label": "defect", "needs_details": "true"})
        assert [item["id"] for item in combined.json()] == [ids["bare"]]

    async with factory() as db:
        mcp = await mcp_agent_tools.list_triage_items(db, labels=["defect"])
        assert {item["id"] for item in mcp} == defect
        mcp_both = await mcp_agent_tools.list_triage_items(db, labels=["defect", "frontend"], limit=1)
        assert [item["id"] for item in mcp_both] == [ids["both"]]
        service = TriageService(db)
        assert await service.count_items(labels=["defect"]) == 3
        assert await service.count_items(labels=["defect"], needs_details=False) == 2
        assert await service.count_items(labels=["missing"]) == 0


async def test_saved_triage_view_keeps_labels_and_needs_details_and_its_count_respects_them(delivery_store):  # noqa: F811
    factory, scenario, _ = delivery_store
    await _seed(factory, scenario)
    async with factory() as db:
        service = SavedViewService(db)
        filters, is_valid, reason = service.normalize_filters(
            SavedViewType.TRIAGE, {"active": True, "labels": ["defect"], "needs_details": False})
        assert is_valid is True and reason is None
        assert filters["labels"] == ["defect"] and filters["needs_details"] is False
        assert await service._count_triage_dashboard_view(filters) == 2

        defaults, is_valid, _ = service.normalize_filters(SavedViewType.TRIAGE, {"active": True})
        assert is_valid is True
        assert defaults["labels"] == [] and defaults["needs_details"] is None
        assert await service._count_triage_dashboard_view(defaults) == 115


def test_saved_triage_view_refuses_malformed_labels_and_needs_details():
    service = SavedViewService(None)  # type: ignore[arg-type]
    for filters in ({"labels": "defect"}, {"labels": [1]}, {"needs_details": "true"}):
        normalized, is_valid, reason = service.normalize_filters(SavedViewType.TRIAGE, filters)
        assert normalized == {} and is_valid is False and reason
